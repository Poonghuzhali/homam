from django.db import models


class ContactInquiry(models.Model):
    class Kind(models.TextChoices):
        CONTACT = "contact", "Contact"
        CONSULTATION = "consultation", "Free Consultation"
        KUMBHA = "kumbhabhishekam", "Kumbhabhishekam"
        CEREMONY = "ceremony", "Ceremony"

    kind = models.CharField(max_length=24, choices=Kind.choices, default=Kind.CONTACT)
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    pooja_name = models.CharField(max_length=160, blank=True)
    preferred_date = models.DateField(blank=True, null=True)
    message = models.TextField(blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Contact inquiries"

    def __str__(self):
        return f"{self.name} — {self.get_kind_display()}"
