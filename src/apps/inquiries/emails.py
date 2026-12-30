import logging

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def _smtp_ready():
    return bool(settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD
                and settings.EMAIL_BACKEND == "django.core.mail.backends.smtp.EmailBackend")


def _notify_recipients():
    raw = (getattr(settings, "BOOKING_NOTIFY_EMAIL", "") or "").strip()
    if not raw:
        return []
    return [e.strip() for e in raw.split(",") if e.strip()]


def send_new_inquiry_notification(inquiry) -> bool:
    """Email admin when a contact / consultation / kumbha form is submitted."""
    if not _smtp_ready():
        logger.warning("Inquiry email skipped: EMAIL_HOST_USER is not set.")
        return False
    recipients = _notify_recipients()
    if not recipients:
        logger.warning("Inquiry email skipped: BOOKING_NOTIFY_EMAIL is not set.")
        return False

    kind_label = inquiry.get_kind_display()
    body = (
        f"New {kind_label} enquiry on the website\n\n"
        f"Name: {inquiry.name}\n"
        f"Phone: {inquiry.phone or '—'}\n"
        f"Email: {inquiry.email or '—'}\n"
        f"Pooja / ceremony: {inquiry.pooja_name or '—'}\n"
        f"Preferred date: {inquiry.preferred_date or 'Not specified'}\n"
        f"Message:\n{(inquiry.message or '—').strip()}\n\n"
        f"Submitted at: {inquiry.created_at:%d %b %Y, %I:%M %p %Z}\n"
    )

    customer_email = (inquiry.email or "").strip()
    reply_to = [customer_email] if customer_email else []
    safe_name = (inquiry.name or "Customer").replace('"', "").replace("<", "").replace(">", "").strip()
    from_header = f"{safe_name} via Homam & Pooja <{settings.EMAIL_HOST_USER}>"

    message = EmailMultiAlternatives(
        subject=f"{kind_label} enquiry — {inquiry.name} ({customer_email or 'no email'})",
        body=body,
        from_email=from_header,
        to=recipients,
        reply_to=reply_to,
    )
    message.attach_alternative(render_to_string("emails/message.html", {"title": "New enquiry", "body": body}), "text/html")

    try:
        message.send(fail_silently=False)
        return True
    except Exception:
        logger.exception("Failed to send inquiry notification for %s (%s)", inquiry.pk, inquiry.kind)
        return False


def send_inquiry_confirmation_to_customer(inquiry) -> bool:
    """Thank-you email to the person who submitted the form."""
    customer_email = (inquiry.email or "").strip()
    if not customer_email:
        return False
    if not _smtp_ready():
        return False

    kind_label = inquiry.get_kind_display()
    support = _notify_recipients()
    reply_to = support or [settings.EMAIL_HOST_USER]

    body = (
        f"Dear {inquiry.name},\n\n"
        f"Thank you for contacting Homam & Pooja Service. We have received your {kind_label.lower()} enquiry.\n\n"
        f"Submitted details:\n"
        f"Phone: {inquiry.phone or '—'}\n"
        f"Pooja / ceremony: {inquiry.pooja_name or '—'}\n"
        f"Preferred date: {inquiry.preferred_date or 'Not specified'}\n"
        f"Message: {(inquiry.message or '—').strip()}\n\n"
        f"Our team will reach out to you shortly on your phone or email.\n\n"
        f"With divine blessings,\n"
        f"Homam & Pooja Service\n"
    )

    message = EmailMultiAlternatives(
        subject=f"We received your enquiry — Homam & Pooja Service",
        body=body,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[customer_email],
        reply_to=reply_to,
    )
    message.attach_alternative(render_to_string("emails/message.html", {"title": "Enquiry received", "body": body}), "text/html")

    try:
        message.send(fail_silently=False)
        return True
    except Exception:
        logger.exception("Failed to send inquiry confirmation to %s", customer_email)
        return False


def send_inquiry_emails(inquiry):
    admin_sent = send_new_inquiry_notification(inquiry)
    customer_sent = send_inquiry_confirmation_to_customer(inquiry)
    return admin_sent, customer_sent
