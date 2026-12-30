from datetime import timedelta

from django import forms
from django.utils import timezone

from .models import ContactInquiry


def _min_preferred_date():
    return timezone.localdate() + timedelta(days=1)


class InquiryForm(forms.ModelForm):
    class Meta:
        model = ContactInquiry
        fields = ["name", "phone", "email", "pooja_name", "preferred_date", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Name", "class": "contact-field__input"}),
            "phone": forms.TextInput(attrs={"placeholder": "Phone", "class": "contact-field__input"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email Address", "class": "contact-field__input"}),
            "pooja_name": forms.TextInput(attrs={"placeholder": "Pooja Name", "class": "contact-field__input"}),
            "preferred_date": forms.DateInput(
                attrs={
                    "placeholder": "mm/dd/yyyy",
                    "class": "contact-field__input",
                    "type": "date",
                }
            ),
            "message": forms.Textarea(
                attrs={"placeholder": "Your Message", "class": "contact-field__input contact-field__textarea", "rows": 4}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["email"].required = True
        self.fields["email"].widget.attrs["required"] = "required"
        min_date = _min_preferred_date().isoformat()
        self.fields["preferred_date"].widget.attrs["min"] = min_date
        self.fields["preferred_date"].widget.attrs["title"] = "From tomorrow onward (not today)"

    def clean_preferred_date(self):
        value = self.cleaned_data.get("preferred_date")
        if value and value < _min_preferred_date():
            raise forms.ValidationError("Preferred date must be from tomorrow onward (today is not allowed).")
        return value