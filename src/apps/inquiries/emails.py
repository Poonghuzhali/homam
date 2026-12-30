import logging

from django.conf import settings
from django.template.loader import render_to_string

from config.mailer import email_ready, send_site_email

logger = logging.getLogger(__name__)


def _notify_recipients():
    raw = (getattr(settings, "BOOKING_NOTIFY_EMAIL", "") or "").strip()
    if not raw:
        return []
    return [e.strip() for e in raw.split(",") if e.strip()]


def send_new_inquiry_notification(inquiry) -> bool:
    """Email admin when a contact / consultation / kumbha form is submitted."""
    if not email_ready():
        logger.warning("Inquiry email skipped: no email provider configured.")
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
    sender_label = f"{safe_name} ({customer_email})" if customer_email else safe_name
    sender_addr = settings.EMAIL_HOST_USER or (recipients[0] if recipients else "")
    html_body = render_to_string("emails/message.html", {"title": "New enquiry", "body": body})

    return send_site_email(
        subject=f"{kind_label} enquiry from {inquiry.name} <{customer_email or 'no email'}>",
        body=body,
        html_body=html_body,
        to=recipients,
        reply_to=reply_to,
        from_email=f"{sender_label} <{sender_addr}>",
        sender_name=sender_label,
    )


def send_inquiry_confirmation_to_customer(inquiry) -> bool:
    """Thank-you email to the person who submitted the form."""
    customer_email = (inquiry.email or "").strip()
    if not customer_email:
        return False
    if not email_ready():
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

    html_body = render_to_string("emails/message.html", {"title": "Enquiry received", "body": body})
    return send_site_email(
        subject="We received your enquiry — Homam & Pooja Service",
        body=body,
        html_body=html_body,
        to=[customer_email],
        reply_to=reply_to,
        from_email=settings.DEFAULT_FROM_EMAIL,
    )


def send_inquiry_emails(inquiry):
    admin_sent = send_new_inquiry_notification(inquiry)
    customer_sent = send_inquiry_confirmation_to_customer(inquiry)
    return admin_sent, customer_sent
