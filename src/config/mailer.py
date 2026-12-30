"""Email delivery helper supporting Brevo HTTPS API (port 443) and Django SMTP fallback."""
import json
import logging
from email.utils import parseaddr
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.mail import EmailMultiAlternatives

logger = logging.getLogger(__name__)

BREVO_ENDPOINT = "https://api.brevo.com/v3/smtp/email"


def brevo_configured() -> bool:
    return bool(getattr(settings, "BREVO_API_KEY", "").strip())


def smtp_configured() -> bool:
    return bool(
        settings.EMAIL_HOST_USER
        and settings.EMAIL_HOST_PASSWORD
        and settings.EMAIL_BACKEND == "django.core.mail.backends.smtp.EmailBackend"
    )


def email_ready() -> bool:
    return brevo_configured() or smtp_configured()


def _sender_parts(from_header=None, sender_name=None):
    default_name, default_email = parseaddr(settings.DEFAULT_FROM_EMAIL or "")
    env_email = (getattr(settings, "EMAIL_HOST_USER", "") or "").strip()
    parsed_name, parsed_email = parseaddr(from_header or "")
    email = parsed_email or default_email or env_email
    name = (sender_name or parsed_name or default_name or "Homam & Pooja Service").strip()
    return name, email


def send_site_email(
    *,
    subject: str,
    body: str,
    html_body: str,
    to: list[str],
    reply_to: list[str] | None = None,
    from_email: str | None = None,
    sender_name: str | None = None,
) -> bool:
    """Send an email via Brevo HTTPS API when configured, else Django SMTP."""
    recipients = [addr.strip() for addr in (to or []) if addr and addr.strip()]
    if not recipients:
        logger.warning("Email skipped: no recipients for subject %r", subject)
        return False

    reply_list = [addr.strip() for addr in (reply_to or []) if addr and addr.strip()]

    if brevo_configured():
        name, sender_email = _sender_parts(from_header=from_email, sender_name=sender_name)
        if not sender_email:
            logger.warning("Brevo email skipped: sender email is not set.")
            return False
        payload = {
            "sender": {"name": name, "email": sender_email},
            "to": [{"email": addr} for addr in recipients],
            "subject": subject,
            "textContent": body,
            "htmlContent": html_body,
        }
        if reply_list:
            payload["replyTo"] = {"email": reply_list[0]}

        request = Request(
            BREVO_ENDPOINT,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "api-key": settings.BREVO_API_KEY.strip(),
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=15) as response:
                if 200 <= response.status < 300:
                    return True
                logger.error("Brevo API returned HTTP %s for %r", response.status, subject)
                return False
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:400]
            logger.error("Brevo API HTTP %s for %r: %s", exc.code, subject, detail)
            return False
        except (URLError, TimeoutError, ValueError) as exc:
            logger.exception("Brevo API request failed for %r: %s", subject, exc)
            return False

    if not smtp_configured():
        logger.warning("Email skipped: neither BREVO_API_KEY nor SMTP credentials are configured.")
        return False

    message = EmailMultiAlternatives(
        subject=subject,
        body=body,
        from_email=from_email or settings.DEFAULT_FROM_EMAIL,
        to=recipients,
        reply_to=reply_list,
    )
    message.attach_alternative(html_body, "text/html")
    try:
        message.send(fail_silently=False)
        return True
    except Exception:
        logger.exception("Failed to send SMTP email for %r", subject)
        return False
