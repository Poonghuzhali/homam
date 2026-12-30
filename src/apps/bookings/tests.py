import hashlib
import hmac
from unittest.mock import patch

from django.test import TestCase, override_settings
from django.urls import reverse

from apps.catalog.models import Service
from .models import Order


@override_settings(RAZORPAY_KEY_ID="rzp_test_example", RAZORPAY_KEY_SECRET="test_secret")
class PaymentFlowTests(TestCase):
    def setUp(self):
        self.service = Service.objects.create(name="Test Homam", slug="test-homam", price_min="11500.00")
        self.client.post(reverse("bookings:add_to_cart", args=[self.service.slug]))
        self.details = {"full_name": "Test Devotee", "phone": "9876543210", "email": "devotee@example.com"}

    @patch("apps.bookings.views.api")
    def test_server_creates_order_using_current_price(self, api):
        api.return_value = {"id": "order_test_1", "amount": 1150000, "currency": "INR"}
        response = self.client.post(reverse("bookings:create_payment_order"), self.details)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(api.call_args.args[2]["amount"], 1150000)
        self.assertEqual(Order.objects.get().status, Order.Status.PENDING)

    @patch("apps.bookings.views.send_booking_emails")
    @patch("apps.bookings.views.api")
    def test_valid_captured_payment_is_paid_once(self, api, emails):
        api.side_effect = [
            {"id": "order_test_1", "amount": 1150000, "currency": "INR"},
            {"order_id": "order_test_1", "amount": 1150000, "currency": "INR", "status": "captured"},
        ]
        self.client.post(reverse("bookings:create_payment_order"), self.details)
        payment_id = "pay_test_1"
        signature = hmac.new(b"test_secret", f"order_test_1|{payment_id}".encode(), hashlib.sha256).hexdigest()
        payload = {"razorpay_order_id": "order_test_1", "razorpay_payment_id": payment_id,
                   "razorpay_signature": signature}
        response = self.client.post(reverse("bookings:checkout"), payload)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get(response.url).status_code, 200)
        self.assertEqual(Order.objects.get().status, Order.Status.PAID)
        self.assertEqual(emails.call_count, 1)
        self.client.post(reverse("bookings:checkout"), payload)
        self.assertEqual(emails.call_count, 1)
        self.client.session.flush()
        self.assertEqual(self.client.get(response.url).status_code, 302)

    @patch("apps.bookings.views.api")
    def test_invalid_signature_does_not_mark_paid(self, api):
        api.return_value = {"id": "order_test_1", "amount": 1150000, "currency": "INR"}
        self.client.post(reverse("bookings:create_payment_order"), self.details)
        self.client.post(reverse("bookings:checkout"), {
            "razorpay_order_id": "order_test_1", "razorpay_payment_id": "pay_test_1",
            "razorpay_signature": "invalid",
        })
        self.assertEqual(Order.objects.get().status, Order.Status.PENDING)

    @patch("apps.bookings.views.api")
    def test_cancelled_payment_is_recorded(self, api):
        api.return_value = {"id": "order_test_1", "amount": 1150000, "currency": "INR"}
        self.client.post(reverse("bookings:create_payment_order"), self.details)
        response = self.client.post(reverse("bookings:payment_event"), {"status": "cancelled"})
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get()
        self.assertEqual(order.status, Order.Status.CANCELLED)
        self.assertEqual(order.transaction.status, Order.Status.CANCELLED)

    @override_settings(RAZORPAY_KEY_SECRET="")
    def test_missing_secret_disables_checkout(self):
        response = self.client.post(reverse("bookings:create_payment_order"), self.details)
        self.assertEqual(response.status_code, 503)
        self.assertFalse(Order.objects.exists())
