from django.contrib import admin

from apps.content.admin_mixins import ImagePreviewMixin

from .models import Category, PanditOption, Service, ServiceBenefit


class ServiceBenefitInline(admin.TabularInline):
    model = ServiceBenefit
    extra = 1


class PanditOptionInline(admin.TabularInline):
    model = PanditOption
    extra = 1


@admin.register(Category)
class CategoryAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "name", "tile_title", "order", "is_featured")
    list_editable = ("order", "is_featured")
    list_display_links = ("thumb", "name")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)
    fieldsets = (
        ("Category", {"fields": ("name", "slug", "description", "order")}),
        (
            "Homepage — Our Services tile",
            {
                "fields": ("is_featured", "tile_title", "tile_button", "tile_link", "icon", "image"),
                "description": "Featured categories appear on the homepage. Upload the arch photo under Image.",
            },
        ),
    )

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(Service)
class ServiceAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = (
        "thumb",
        "name",
        "sku",
        "price_min",
        "price_max",
        "mode",
        "is_active",
        "is_online_pooja",
        "order",
    )
    list_display_links = ("thumb", "name")
    list_filter = ("mode", "is_active", "is_online_pooja", "categories")
    list_editable = ("is_active", "is_online_pooja", "order")
    search_fields = ("name", "sku", "short_description")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("categories",)
    inlines = [ServiceBenefitInline, PanditOptionInline]
    fieldsets = (
        (None, {"fields": ("name", "slug", "sku", "categories", "image")}),
        ("Copy", {"fields": ("short_description", "description")}),
        ("Pricing & mode", {"fields": ("price_min", "price_max", "mode", "location_label")}),
        ("Flags", {"fields": ("is_featured", "is_active", "is_online_pooja", "order")}),
    )

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"
