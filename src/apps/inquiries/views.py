from django.contrib import messages
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .emails import send_inquiry_emails
from .forms import InquiryForm
from .models import ContactInquiry


@require_POST
def submit_inquiry(request):
    form = InquiryForm(request.POST)
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "/"
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        next_url = "/"
    if form.is_valid():
        inquiry = form.save(commit=False)
        requested_kind = request.POST.get("kind") or ContactInquiry.Kind.CONTACT
        inquiry.kind = requested_kind if requested_kind in ContactInquiry.Kind.values else ContactInquiry.Kind.CONTACT
        inquiry.save()
        send_inquiry_emails(inquiry)
        messages.success(request, "Thank you. Our team will get back to you with the best solutions.")
    else:
        messages.error(request, "Please fill the required fields and try again.")
    return redirect(next_url)
