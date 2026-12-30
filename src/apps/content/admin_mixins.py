from django.contrib.admin.widgets import AdminFileWidget
from django.db import models
from django.utils.html import format_html
from django.utils.safestring import mark_safe


class PreviewClearableFileInput(AdminFileWidget):
    def render(self, name, value, attrs=None, renderer=None):
        # Django's AdminFileWidget reads value.url while rendering the "Currently"
        # link. An empty ImageFieldFile can be truthy in some admin form paths.
        if value is not None and not getattr(value, "name", None):
            value = None
        html = super().render(name, value, attrs, renderer)
        try:
            url = value.url if value else None
        except ValueError:
            url = None
        if url:
            preview = format_html(
                '<div class="field-image_preview"><img src="{}" alt="Current image" /></div>',
                url,
            )
            return mark_safe(preview + html)
        return html


class ImagePreviewMixin:
    """Show a live thumbnail next to every ImageField in Django admin."""

    class Media:
        css = {"all": ("admin/homam_admin.css",)}

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        formfield = super().formfield_for_dbfield(db_field, request, **kwargs)
        if formfield and isinstance(db_field, models.ImageField):
            formfield.widget = PreviewClearableFileInput()
        return formfield

    @staticmethod
    def thumb_html(file, height=42, width=64):
        if file and getattr(file, "name", None):
            return format_html(
                '<img src="{}" style="height:{}px;width:{}px;object-fit:cover;border-radius:6px;" />',
                file.url,
                height,
                width,
            )
        return "—"
