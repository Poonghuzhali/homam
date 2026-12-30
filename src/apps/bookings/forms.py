import re

from django import forms
from django.utils import timezone


class BookingDetailsForm(forms.Form):
    full_name = forms.CharField(max_length=120)
    phone = forms.CharField(max_length=30)
    email = forms.EmailField()
    ritual_date = forms.DateField(required=False)
    prasadam_address = forms.CharField(required=False, max_length=1000)

    def clean_phone(self):
        value = self.cleaned_data["phone"].strip()
        if len(re.sub(r"\D", "", value)) < 10:
            raise forms.ValidationError("Enter a valid phone number.")
        return value

    def clean_ritual_date(self):
        value = self.cleaned_data["ritual_date"]
        if value and value <= timezone.localdate():
            raise forms.ValidationError("Choose a date from tomorrow onward.")
        return value
