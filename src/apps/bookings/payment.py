"""Small Razorpay Test Mode API client. No card data passes through this app."""
import base64
import hashlib
import hmac
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings


class PaymentError(Exception):
    pass


def configured():
    key = settings.RAZORPAY_KEY_ID
    return bool(key and key.startswith("rzp_test_") and settings.RAZORPAY_KEY_SECRET)


def api(method, path, payload=None):
    if not configured():
        raise PaymentError("Razorpay Test Mode keys are not configured.")
    auth = base64.b64encode(
        f"{settings.RAZORPAY_KEY_ID}:{settings.RAZORPAY_KEY_SECRET}".encode()
    ).decode()
    request = Request(
        "https://api.razorpay.com/v1/" + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": "Basic " + auth, "Content-Type": "application/json"},
        method=method,
    )
    try:
        with urlopen(request, timeout=15) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise PaymentError("Razorpay could not process this request. Please try again.") from exc


def verify_signature(order_id, payment_id, signature):
    if not (configured() and order_id and payment_id and signature):
        return False
    expected = hmac.new(
        settings.RAZORPAY_KEY_SECRET.encode(),
        f"{order_id}|{payment_id}".encode(),
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
