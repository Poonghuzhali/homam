from decimal import Decimal
import logging
from datetime import date, datetime, timedelta

from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.catalog.models import PanditOption, Service

from .emails import send_booking_emails
from .forms import BookingDetailsForm
from .payment import PaymentError, api, configured, verify_signature
from .models import Order, OrderItem, PaymentTransaction

logger = logging.getLogger(__name__)


def _min_ritual_date() -> date:
    """Earliest selectable ritual date (tomorrow, IST)."""
    return timezone.localdate() + timedelta(days=1)


def _parse_ritual_date(raw):
    if not raw:
        return None, None
    try:
        parsed = datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError:
        return None, "Please enter a valid ritual date."
    if parsed < _min_ritual_date():
        return None, "Preferred ritual date must be from tomorrow onward (today is not allowed)."
    return parsed, None


def _checkout_context(request, items, subtotal):
    return {
        "items": items,
        "subtotal": subtotal,
        "total": subtotal,
        "count": len(items),
        "razorpay_key_id": settings.RAZORPAY_KEY_ID,
        "razorpay_enabled": configured(),
        "amount_paise": int(subtotal * 100),
        "min_ritual_date": _min_ritual_date().isoformat(),
    }


def _cart(request):
    return request.session.setdefault("cart", {})


def _save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def _cart_items(request):
    cart = request.session.get("cart", {})
    items = []
    subtotal = Decimal("0")
    for key, raw in cart.items():
        try:
            service = Service.objects.get(slug=raw.get("slug"), is_active=True)
        except Service.DoesNotExist:
            continue
        try:
            qty = max(1, min(20, int(raw.get("qty", 1))))
        except (TypeError, ValueError):
            qty = 1
        option = PanditOption.objects.filter(pk=raw.get("option_id"), service=service).first() if raw.get("option_id") else None
        price = option.price if option else service.price_min
        line = price * qty
        subtotal += line
        items.append(
            {
                "key": key,
                "service": service,
                "qty": qty,
                "price": price,
                "line_total": line,
                "pandit_label": option.label if option else "1 Main Pandit",
                "location": raw.get("location") or service.location_label,
            }
        )
    return items, subtotal


@require_POST
def add_to_cart(request, slug):
    service = get_object_or_404(Service, slug=slug, is_active=True)
    option_id = request.POST.get("pandit_option")
    price = service.price_min
    pandit_label = "1 Main Pandit"
    if option_id:
        option = PanditOption.objects.filter(pk=option_id, service=service).first()
        if not option:
            messages.error(request, "Select a valid pandit option.")
            return redirect(service.get_absolute_url())
        price = option.price
        pandit_label = option.label
    cart = request.session.get("cart", {})
    key = f"{service.slug}:{option_id or 'default'}"
    if key in cart:
        cart[key]["qty"] = int(cart[key].get("qty", 1)) + 1
    else:
        cart[key] = {
            "slug": service.slug,
            "qty": 1,
            "option_id": option_id or "",
            "pandit_label": pandit_label,
            "location": service.location_label,
        }
    _save_cart(request, cart)
    messages.success(request, f"{service.name} has been added to your cart.")
    next_url = request.POST.get("next") or reverse("bookings:cart")
    if not next_url.startswith("/") or next_url.startswith("//"):
        next_url = reverse("bookings:cart")
    if request.POST.get("book_now"):
        return redirect("bookings:checkout_page")
    return redirect(next_url)


@require_POST
def remove_from_cart(request, key):
    cart = request.session.get("cart", {})
    cart.pop(key, None)
    _save_cart(request, cart)
    messages.info(request, "Item removed from cart.")
    return redirect("bookings:cart")


@require_POST
def update_cart(request):
    cart = request.session.get("cart", {})
    for key, item in cart.items():
        try:
            qty = int(request.POST.get(f"qty_{key}", item.get("qty", 1)))
        except (TypeError, ValueError):
            qty = 1
        item["qty"] = max(1, min(20, qty))
    _save_cart(request, cart)
    messages.success(request, "Cart updated.")
    return redirect("bookings:cart")


@never_cache
def cart_view(request):
    items, subtotal = _cart_items(request)
    return render(
        request,
        "bookings/cart.html",
        {
            "items": items,
            "subtotal": subtotal,
            "additional": Decimal("0"),
            "total": subtotal,
            "count": len(items),
        },
    )


def _create_pending_order(form, items, subtotal):
    data = form.cleaned_data
    booking_id = "SHS" + timezone.now().strftime("%Y%m%d") + get_random_string(6, "0123456789")
    order = Order.objects.create(
        booking_id=booking_id,
        full_name=data["full_name"], phone=data["phone"], email=data["email"],
        ritual_date=data["ritual_date"], prasadam_address=data["prasadam_address"],
        payment_method="Razorpay Test", status=Order.Status.PENDING,
        subtotal=subtotal, total=subtotal,
    )
    OrderItem.objects.bulk_create([
        OrderItem(
            order=order, service=item["service"], name=item["service"].name,
            location_label=item["location"], pandit_label=item["pandit_label"],
            quantity=item["qty"], unit_price=item["price"], line_total=item["line_total"],
        ) for item in items
    ])
    return order


@require_POST
def create_payment_order(request):
    if not configured():
        return JsonResponse({"error": "Razorpay Test Mode is not configured."}, status=503)
    form = BookingDetailsForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"error": "Please check your booking details.", "fields": form.errors}, status=400)
    items, subtotal = _cart_items(request)
    if not items or subtotal <= 0:
        return JsonResponse({"error": "Your cart is empty."}, status=400)
    order = _create_pending_order(form, items, subtotal)
    try:
        gateway_order = api("POST", "orders", {
            "amount": int(subtotal * 100), "currency": "INR", "receipt": order.booking_id,
            "notes": {"booking_id": order.booking_id},
        })
        if (not gateway_order.get("id") or gateway_order.get("amount") != int(subtotal * 100)
                or gateway_order.get("currency") != "INR"):
            raise PaymentError("The payment amount did not match your booking.")
    except PaymentError as exc:
        order.status = Order.Status.FAILED
        order.save(update_fields=["status"])
        return JsonResponse({"error": str(exc)}, status=502)
    order.razorpay_order_id = gateway_order["id"]
    order.save(update_fields=["razorpay_order_id"])
    PaymentTransaction.objects.create(
        order=order, gateway_order_id=order.razorpay_order_id,
        amount_paise=int(subtotal * 100), currency="INR",
    )
    request.session["pending_booking_id"] = order.booking_id
    return JsonResponse({"order_id": order.razorpay_order_id, "key": settings.RAZORPAY_KEY_ID,
                         "amount": int(subtotal * 100), "currency": "INR"})


@require_POST
def payment_event(request):
    status = request.POST.get("status")
    if status not in (Order.Status.FAILED, Order.Status.CANCELLED):
        return JsonResponse({"error": "Invalid payment status."}, status=400)
    booking_id = request.session.get("pending_booking_id")
    if not booking_id:
        return JsonResponse({"error": "No pending payment."}, status=400)
    with transaction.atomic():
        order = Order.objects.select_for_update().filter(booking_id=booking_id).first()
        if not order or order.status != Order.Status.PENDING:
            return JsonResponse({"error": "Payment is already finalized."}, status=409)
        order.status = status
        order.save(update_fields=["status"])
        PaymentTransaction.objects.filter(order=order).update(status=status)
    request.session.pop("pending_booking_id", None)
    return JsonResponse({"status": status})


@require_POST
def checkout(request):
    booking_id = request.session.get("pending_booking_id")
    order_id = (request.POST.get("razorpay_order_id") or "").strip()
    payment_id = (request.POST.get("razorpay_payment_id") or "").strip()
    signature = (request.POST.get("razorpay_signature") or "").strip()

    if not (order_id and payment_id and signature):
        logger.warning(
            "Checkout verification missing fields: order_id=%s payment_id=%s has_sig=%s session_booking=%s",
            bool(order_id), bool(payment_id), bool(signature), bool(booking_id),
        )
        messages.error(request, "Payment verification failed. Please retry checkout.")
        return redirect("bookings:checkout_page")

    if not verify_signature(order_id, payment_id, signature):
        logger.warning(
            "Checkout signature mismatch: order_id=%s payment_id=%s session_booking=%s",
            order_id, payment_id, booking_id,
        )
        messages.error(request, "Payment verification failed. Please retry checkout.")
        return redirect("bookings:checkout_page")

    order = Order.objects.filter(razorpay_order_id=order_id).first()
    if booking_id and order and order.booking_id != booking_id:
        logger.warning(
            "Checkout booking mismatch: session=%s db=%s order_id=%s",
            booking_id, order.booking_id, order_id,
        )
        order = Order.objects.filter(booking_id=booking_id, razorpay_order_id=order_id).first()
    if not order:
        logger.warning("Checkout order not found for razorpay_order_id=%s", order_id)
        messages.error(request, "Booking and payment order did not match.")
        return redirect("bookings:checkout_page")

    if order.status == Order.Status.PAID and order.razorpay_payment_id == payment_id:
        request.session.pop("cart", None)
        request.session.pop("pending_booking_id", None)
        request.session["confirmed_booking_id"] = order.booking_id
        request.session.modified = True
        request.session.save()
        return redirect("bookings:payment_success", booking_id=order.booking_id)

    try:
        payment = api("GET", f"payments/{payment_id}")
    except PaymentError as exc:
        logger.exception("Checkout Razorpay fetch failed for %s: %s", payment_id, exc)
        messages.error(request, str(exc))
        return redirect("bookings:checkout_page")

    if (payment.get("order_id") != order_id or payment.get("status") != "captured"
            or payment.get("currency") != "INR" or payment.get("amount") != int(order.total * 100)):
        logger.warning(
            "Checkout payment check failed for %s: order=%s status=%s currency=%s amount=%s expected=%s",
            payment_id, payment.get("order_id"), payment.get("status"),
            payment.get("currency"), payment.get("amount"), int(order.total * 100),
        )
        messages.error(request, "Payment is not captured for the expected amount.")
        return redirect("bookings:checkout_page")

    send_confirmation = False
    with transaction.atomic():
        locked = Order.objects.select_for_update().get(pk=order.pk)
        if locked.status != Order.Status.PAID:
            locked.status = Order.Status.PAID
            locked.razorpay_payment_id = payment_id
            locked.save(update_fields=["status", "razorpay_payment_id"])
            PaymentTransaction.objects.filter(order=locked).update(
                status=Order.Status.PAID, gateway_payment_id=payment_id,
            )
            send_confirmation = True
    if send_confirmation:
        send_booking_emails(locked)
    request.session.pop("cart", None)
    request.session.pop("pending_booking_id", None)
    request.session["confirmed_booking_id"] = order.booking_id
    request.session.modified = True
    request.session.save()
    return redirect("bookings:payment_success", booking_id=order.booking_id)


@never_cache
def checkout_page(request):
    items, subtotal = _cart_items(request)
    if not items:
        messages.warning(request, "Your cart is empty. Please add a service to continue.")
        return redirect("catalog:services")
    return render(request, "bookings/checkout.html", _checkout_context(request, items, subtotal))


@never_cache
def payment_success(request, booking_id):
    if request.session.get("confirmed_booking_id") != booking_id:
        return redirect("catalog:services")
    order = get_object_or_404(Order, booking_id=booking_id, status=Order.Status.PAID)
    if request.session.get("cart") or request.session.get("pending_booking_id"):
        request.session.pop("cart", None)
        request.session.pop("pending_booking_id", None)
        request.session.modified = True
        request.session.save()
    return render(request, "bookings/success.html", {"order": order})
