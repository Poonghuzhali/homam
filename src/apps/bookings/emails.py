import logging

from django.conf import settings
from django.template.loader import render_to_string

from config.mailer import email_ready, send_site_email

logger = logging.getLogger(__name__)


def _booking_recipients():
    raw = (getattr(settings, "BOOKING_NOTIFY_EMAIL", "") or "").strip()
    if not raw:
        return []
    return [e.strip() for e in raw.split(",") if e.strip()]


def _order_item_lines(order):
    lines = []
    for item in order.items.all():
        lines.append(
            f"  • {item.name} × {item.quantity} — ₹{item.line_total} "
            f"({item.pandit_label or 'Pandit'}, {item.location_label or 'Location'})"
        )
    return "\n".join(lines) if lines else "  (none)"


def send_new_booking_notification(order) -> bool:
    """Email admin when a customer completes checkout."""
    if not email_ready():
        logger.warning("Booking email skipped: no email provider configured.")
        return False
    recipients = _booking_recipients()
    if not recipients:
        logger.warning("Booking email skipped: BOOKING_NOTIFY_EMAIL is not set.")
        return False

    body = (
        f"New service booking on the website\n\n"
        f"Booking ID: {order.booking_id}\n"
        f"Customer name: {order.full_name}\n"
        f"Phone: {order.phone}\n"
        f"Email: {order.email}\n"
        f"Preferred ritual date: {order.ritual_date or 'Not specified'}\n"
        f"Prasadam / address: {order.prasadam_address or '—'}\n"
        f"Payment method: {order.payment_method}\n"
        f"Status: {order.get_status_display()}\n"
        f"Total: ₹{order.total}\n\n"
        f"Services booked:\n{_order_item_lines(order)}\n\n"
        f"Placed at: {order.created_at:%d %b %Y, %I:%M %p %Z}\n"
    )

    html_body = render_to_string("emails/message.html", {"title": "New booking", "body": body})
    return send_site_email(
        subject=f"New booking {order.booking_id} — {order.full_name}",
        body=body,
        html_body=html_body,
        to=recipients,
        reply_to=[order.email] if order.email else [],
        from_email=settings.DEFAULT_FROM_EMAIL,
    )


def send_booking_confirmation_to_customer(order) -> bool:
    """Email the customer a payment / booking confirmation."""
    customer_email = (order.email or "").strip()
    if not customer_email:
        logger.warning("Customer confirmation skipped: no email on order %s", order.booking_id)
        return False
    if not email_ready():
        logger.warning("Customer confirmation skipped: no email provider configured.")
        return False

    support = _booking_recipients()
    reply_to = support or [settings.EMAIL_HOST_USER]

    payment_ref = ""
    if order.razorpay_payment_id:
        payment_ref = f"Payment reference (Razorpay): {order.razorpay_payment_id}\n"

    body = (
        f"Dear {order.full_name},\n\n"
        f"Thank you for booking with Homam & Pooja Service. Your payment has been received and "
        f"your ritual booking is confirmed.\n\n"
        f"──────── Booking details ────────\n"
        f"Booking ID: {order.booking_id}\n"
        f"Payment status: {order.get_status_display()}\n"
        f"Payment method: {order.payment_method}\n"
        f"{payment_ref}"
        f"Amount paid: ₹{order.total}\n"
        f"Preferred ritual date: {order.ritual_date or 'We will confirm with you'}\n"
        f"Prasadam / delivery address: {order.prasadam_address or '—'}\n\n"
        f"Services:\n{_order_item_lines(order)}\n\n"
        f"──────── Next steps ────────\n"
        f"Our team will contact you on {order.phone} to finalise the Sankalpam and schedule.\n"
        f"For any questions, reply to this email or call us.\n\n"
        f"With divine blessings,\n"
        f"Homam & Pooja Service\n"
    )

    html_body = render_to_string("emails/message.html", {"title": "Booking confirmed", "body": body})
    return send_site_email(
        subject=f"Booking confirmed — {order.booking_id}",
        body=body,
        html_body=html_body,
        to=[customer_email],
        reply_to=reply_to,
        from_email=settings.DEFAULT_FROM_EMAIL,
    )


def send_booking_emails(order):
    """Notify admin and customer; failures are logged independently."""
    admin_sent = send_new_booking_notification(order)
    customer_sent = send_booking_confirmation_to_customer(order)
    return admin_sent, customer_sent
