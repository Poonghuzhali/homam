from django.contrib import admin

from .models import ContactInquiry


@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "phone", "email", "pooja_name", "is_read", "created_at")
    list_filter = ("kind", "is_read", "created_at")
    search_fields = ("name", "email", "phone", "message", "pooja_name")
    list_editable = ("is_read",)
    readonly_fields = ("created_at",)
