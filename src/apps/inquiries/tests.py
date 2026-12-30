from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import ContactInquiry


class InquirySubmissionTests(TestCase):
    @patch("apps.inquiries.views.send_inquiry_emails")
    def test_valid_inquiry_saves_and_notifies(self, send_emails):
        response = self.client.post(reverse("inquiries:submit"), {
            "name": "Test Devotee", "email": "devotee@example.com",
            "phone": "9876543210", "kind": "consultation", "next": "/contact/",
        })
        self.assertRedirects(response, "/contact/", fetch_redirect_response=False)
        inquiry = ContactInquiry.objects.get()
        self.assertEqual(inquiry.kind, ContactInquiry.Kind.CONSULTATION)
        send_emails.assert_called_once_with(inquiry)

    @patch("apps.inquiries.views.send_inquiry_emails")
    def test_external_redirect_and_invalid_kind_are_rejected(self, send_emails):
        response = self.client.post(reverse("inquiries:submit"), {
            "name": "Test Devotee", "kind": "unrecognized",
            "next": "https://example.org/other-site",
        })
        self.assertRedirects(response, "/", fetch_redirect_response=False)
        self.assertEqual(ContactInquiry.objects.get().kind, ContactInquiry.Kind.CONTACT)
        send_emails.assert_called_once()
