from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html, format_html_join

from .admin_mixins import ImagePreviewMixin
from .models import (
    AboutHighlight,
    ApproachCard,
    CeremonyGroup,
    CeremonyItem,
    Event,
    GalleryImage,
    GalleryVideo,
    HeroSlide,
    HomeHighlight,
    HomePage, AboutPage, CeremoniesPage, KumbhaPage, ContactPage, PageBanners,
    HeaderSettings, FooterSettings, NavigationLink, ServicesPage, OnlinePoojaPage,
    EventsPage, MantrasPage, GalleryPage, LocationsPage, BookingPage,
    PageSection,
    PageSEO,
    KumbhaProcessStep,
    KumbhaType,
    Location,
    Mantra,
    SiteSetting,
    Testimonial,
    TrustPoint,
    VedicPrinciple,
)


class CeremonyItemInline(admin.TabularInline):
    model = CeremonyItem
    extra = 1


@admin.register(SiteSetting)
class SiteSettingAdmin(ImagePreviewMixin, admin.ModelAdmin):
    readonly_fields = ("cms_image_guide",)

    fieldsets = (
        (
            "Homepage & site images — quick links",
            {
                "fields": ("cms_image_guide",),
                "description": "Use the file fields below to replace images on this page. Other homepage photos are edited in the sections linked here.",
            },
        ),
        ("Brand & logo", {"fields": ("site_name", "brand_name", "tagline", "logo", "footer_diya", "gopuram_image")}),
        ("Contact", {"fields": ("phone_primary", "phone_secondary", "email", "address", "map_embed_url")}),
        ("Social links", {"fields": ("instagram", "facebook", "youtube")}),
        ("Homepage stats", {"fields": ("homams_count", "poojas_count", "ceremonies_count", "kumbhabhishekam_count", "google_rating", "review_count")}),
        ("Homepage — traditions", {"fields": ("traditions_title", "traditions_text", "traditions_image", "traditions_button")}),
        ("Homepage — worldwide banner", {"fields": ("worldwide_title", "worldwide_text", "worldwide_image")}),
        (
            "Homepage — journey / Vedas split",
            {
                "fields": (
                    "journey_title",
                    "journey_text",
                    "journey_price_label",
                    "journey_price",
                    "journey_button",
                    "journey_diya",
                    "preserve_title",
                    "preserve_text",
                    "vedas_image",
                )
            },
        ),
        ("Homepage — help band", {"fields": ("help_title", "help_text", "help_image", "help_button")}),
        (
            "Page banner images",
            {
                "fields": (
                    "banner_services",
                    "banner_events",
                    "banner_mantras",
                    "banner_online_pooja",
                    "banner_locations",
                    "banner_gallery",
                )
            },
        ),
        (
            "About page",
            {
                "fields": (
                    "about_eyebrow",
                    "about_title",
                    "about_subtitle",
                    "who_we_are_title",
                    "who_we_are_text",
                    "purpose_title",
                    "purpose_text",
                    "purpose_points",
                    "purpose_image",
                    "commitment_title",
                    "commitment_text",
                    "commitment_image",
                    "about_cta_title",
                    "about_cta_text",
                )
            },
        ),
        (
            "Ceremonies page",
            {
                "fields": (
                    "ceremonies_title",
                    "ceremonies_intro",
                    "ceremonies_hero",
                    "special_occasion_title",
                    "special_occasion_text",
                    "special_occasion_image",
                )
            },
        ),
        (
            "Kumbhabhishekam page",
            {
                "fields": (
                    "kumbha_title",
                    "kumbha_intro",
                    "kumbha_hero",
                    "kumbha_types_intro",
                    "prana_title",
                    "prana_text",
                    "prana_image",
                    "kumbha_form_title",
                    "kumbha_form_text",
                )
            },
        ),
        ("Contact page", {"fields": ("contact_eyebrow", "contact_title", "contact_subtitle", "consult_title", "consult_text", "contact_consult_image")}),
    )

    def cms_image_guide(self, obj):
        rows = [
            (reverse("admin:content_heroslide_changelist"), "Hero slider — top banner images"),
            (reverse("admin:catalog_category_changelist"), "Categories — Our Services tile photos (Homam, Poojas, …)"),
            (reverse("admin:content_approachcard_changelist"), "Approach cards — Devotional Approach section photos"),
            (reverse("admin:content_galleryvideo_changelist"), "Gallery videos — homepage video thumbnails"),
            (reverse("admin:content_galleryimage_changelist"), "Gallery photos"),
            (reverse("admin:catalog_service_changelist"), "Services — product / ritual listing images"),
            (reverse("admin:content_event_changelist"), "Events — event images"),
        ]
        items = format_html_join("", "<li><a href='{}'>{}</a></li>", rows)
        return format_html(
            '<div class="homam-cms-guide">'
            "<strong>Every image on the site can be changed from the admin.</strong> "
            "On this screen, scroll to each section and use <em>Choose File</em> next to an image field "
            "(a preview appears when an image is already uploaded). "
            "Also edit: <ul>{}</ul></div>",
            items,
        )

    cms_image_guide.short_description = "Image editing guide"

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


# The proxies share the single settings row, but give each page its own
# standard Django admin entry and section-specific edit form.
SiteSettingAdmin.fieldsets = SiteSettingAdmin.fieldsets[:3] + (SiteSettingAdmin.fieldsets[3],)


class PageSettingsAdmin(ImagePreviewMixin, admin.ModelAdmin):
    def get_queryset(self, request):
        self.model.get_solo()
        return super().get_queryset(request)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = self.model.get_solo()
        from django.shortcuts import redirect
        return redirect(reverse(f"admin:content_{self.model._meta.model_name}_change", args=(obj.pk,)))


@admin.register(HomePage)
class HomePageAdmin(PageSettingsAdmin):
    readonly_fields = ("home_section_guide",)
    fieldsets = (
        ("01 - Hero", {"fields": ("home_section_guide",)}),
        ("02 - Spiritual purpose", {"fields": ("traditions_title", "traditions_text", "traditions_image", "traditions_button")}),
        ("03 - Services", {"description": "Edit tile photos, descriptions and links in Categories (homepage Our Services).", "fields": ("services_title", "services_subtitle")}),
        ("04 - Online Pooja Worldwide", {"fields": ("worldwide_title", "worldwide_text", "worldwide_image", "worldwide_button", "worldwide_pill_one", "worldwide_pill_two", "worldwide_pill_three")}),
        ("05 - Numbers", {"fields": ("homams_count", "stats_label_one", "poojas_count", "stats_label_two", "ceremonies_count", "stats_label_three", "kumbhabhishekam_count", "stats_label_four")}),
        ("06 - Devotional approach", {"description": "Edit individual photos and cards in Approach cards (homepage).", "fields": ("approach_title", "approach_subtitle")}),
        ("07 - Devotion and trust", {"description": "Edit individual cards in Trust points.", "fields": ("trust_title", "trust_subtitle")}),
        ("08 - Homam journey and Vedas", {"fields": ("journey_title", "journey_text", "journey_price_label", "journey_price", "journey_button", "journey_diya", "preserve_title", "preserve_text", "vedas_image")}),
        ("09 - Videos", {"description": "Edit individual videos in Gallery videos.", "fields": ("videos_title", "videos_subtitle", "videos_button")}),
        ("10 - Google reviews", {"description": "Edit individual reviews in Testimonials.", "fields": ("reviews_title", "google_rating", "review_count")}),
        ("11 - Help banner", {"fields": ("help_title", "help_text", "help_image", "help_button")}),
    )

    def home_section_guide(self, obj):
        links = [
            ("Page section order and visibility", "content_pagesection"),
            ("Hero slides", "content_heroslide"),
            ("Spiritual purpose highlights", "content_homehighlight"),
            ("Services tiles", "catalog_category"),
            ("Devotional approach cards", "content_approachcard"),
            ("Trust cards", "content_trustpoint"),
            ("Videos", "content_galleryvideo"),
            ("Testimonials", "content_testimonial"),
        ]
        return format_html_join(
            " ", '<a class="button" href="{}">{}</a>',
            ((reverse(f"admin:{model}_changelist"), label) for label, model in links),
        )

    home_section_guide.short_description = "Edit home page sections and cards"


@admin.register(AboutPage)
class AboutPageAdmin(PageSettingsAdmin):
    fieldsets = (("About page", {"fields": ("about_eyebrow", "about_title", "about_subtitle", "who_we_are_title", "who_we_are_text", "purpose_title", "purpose_text", "purpose_points", "purpose_image", "about_principles_title", "about_principles_intro", "commitment_title", "commitment_text", "commitment_image", "about_cta_title", "about_cta_text")}),)


@admin.register(CeremoniesPage)
class CeremoniesPageAdmin(PageSettingsAdmin):
    fieldsets = (("Ceremonies page", {"fields": ("ceremonies_title", "ceremonies_intro", "ceremonies_hero", "special_occasion_title", "special_occasion_text", "special_occasion_image")}),)


@admin.register(KumbhaPage)
class KumbhaPageAdmin(PageSettingsAdmin):
    fieldsets = (("Kumbhabhishekam page", {"fields": ("kumbha_title", "kumbha_intro", "kumbha_hero", "kumbha_types_title", "kumbha_types_intro", "prana_title", "prana_text", "prana_image", "kumbha_process_title", "kumbha_form_title", "kumbha_form_text")}),)


@admin.register(ContactPage)
class ContactPageAdmin(PageSettingsAdmin):
    fieldsets = (("Contact page", {"fields": ("contact_eyebrow", "contact_title", "contact_subtitle", "consult_title", "consult_text", "contact_consult_image")}),)


@admin.register(PageBanners)
class PageBannersAdmin(PageSettingsAdmin):
    fieldsets = (("Page banner images", {"fields": ("banner_services", "banner_events", "banner_mantras", "banner_online_pooja", "banner_locations", "banner_gallery")}),)


@admin.register(HeaderSettings)
class HeaderSettingsAdmin(PageSettingsAdmin):
    fieldsets = (("Header and brand", {"fields": ("site_name", "logo", "brand_name")}),)


@admin.register(FooterSettings)
class FooterSettingsAdmin(PageSettingsAdmin):
    fieldsets = (
        ("Footer text and artwork", {"fields": ("brand_name", "tagline", "footer_diya", "footer_quick_title", "footer_more_title", "footer_contact_title", "footer_copyright")}),
        ("Contact and social links", {"fields": ("phone_primary", "phone_secondary", "email", "instagram", "facebook", "youtube")}),
    )


@admin.register(NavigationLink)
class NavigationLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "area", "url", "order", "is_active")
    list_editable = ("order", "is_active")
    list_filter = ("area", "is_active")
    search_fields = ("label", "url")


@admin.register(PageSection)
class PageSectionAdmin(admin.ModelAdmin):
    list_display = ("page", "title", "key", "order", "is_visible", "theme", "spacing")
    list_editable = ("order", "is_visible", "theme", "spacing")
    list_filter = ("page", "is_visible")
    search_fields = ("page", "title", "key")
    readonly_fields = ("page", "key", "title")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(PageSEO)
class PageSEOAdmin(admin.ModelAdmin):
    list_display = ("path", "title", "is_active")
    list_editable = ("is_active",)
    search_fields = ("path", "title")


@admin.register(ServicesPage)
class ServicesPageAdmin(PageSettingsAdmin):
    fieldsets = (("Services banner and listing", {"fields": ("banner_services", "services_page_title", "services_page_intro", "assistance_title", "assistance_text", "assistance_button")}),)


@admin.register(OnlinePoojaPage)
class OnlinePoojaPageAdmin(PageSettingsAdmin):
    fieldsets = (("Online Pooja banner and listing", {"fields": ("banner_online_pooja", "online_page_title", "online_page_intro", "assistance_title", "assistance_text", "assistance_button")}),)


@admin.register(EventsPage)
class EventsPageAdmin(PageSettingsAdmin):
    fieldsets = (("Events page", {"fields": ("banner_events", "events_page_title", "events_page_intro")}),)


@admin.register(MantrasPage)
class MantrasPageAdmin(PageSettingsAdmin):
    fieldsets = (("Mantras page", {"fields": ("banner_mantras", "mantras_page_title", "mantras_page_intro", "assistance_title", "assistance_text", "assistance_button")}),)


@admin.register(GalleryPage)
class GalleryPageAdmin(PageSettingsAdmin):
    fieldsets = (("Gallery page", {"fields": ("banner_gallery", "gallery_page_title", "gallery_page_intro", "gallery_photos_title", "gallery_videos_title")}),)


@admin.register(LocationsPage)
class LocationsPageAdmin(PageSettingsAdmin):
    fieldsets = (("Locations page", {"fields": ("banner_locations", "locations_page_title", "locations_find_title", "address", "map_embed_url")}),)


@admin.register(BookingPage)
class BookingPageAdmin(PageSettingsAdmin):
    fieldsets = (("Cart and checkout", {"fields": ("cart_title", "checkout_title", "checkout_intro", "success_title")}),)


@admin.register(HeroSlide)
class HeroSlideAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "overlay_style", "order", "is_active")
    list_editable = ("order", "is_active")
    list_display_links = ("thumb", "title")
    fieldsets = (
        ("Slide text & button", {"fields": ("mantra", "title", "subtitle", "button_text", "button_link")}),
        (
            "Slide image",
            {
                "fields": ("image", "overlay_style"),
                "description": "Large background image for this hero slide. Overlay style controls the white corner shape.",
            },
        ),
        ("Publishing", {"fields": ("order", "is_active")}),
    )

    def thumb(self, obj):
        return self.thumb_html(obj.image, 48, 86)

    thumb.short_description = "Image"


@admin.register(HomeHighlight)
class HomeHighlightAdmin(admin.ModelAdmin):
    list_display = ("title", "icon", "order")
    list_editable = ("icon", "order")


@admin.register(ApproachCard)
class ApproachCardAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "icon", "order")
    list_editable = ("order",)
    list_display_links = ("thumb", "title")
    search_fields = ("title", "description")
    fieldsets = (
        (None, {"fields": ("title", "order")}),
        (
            "Card image",
            {
                "fields": ("image",),
                "description": "Upload the photo shown at the top of this card on the homepage (Our Devotional Approach).",
            },
        ),
        (
            "Text & icon",
            {
                "fields": ("description", "icon"),
                "description": "Icon keys: prayer, kalash, diya (see site icon set).",
            },
        ),
    )

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(TrustPoint)
class TrustPointAdmin(admin.ModelAdmin):
    list_display = ("title", "order")
    list_editable = ("order",)


@admin.register(Event)
class EventAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "badge", "event_date", "is_active", "order")
    list_editable = ("is_active", "order")
    list_display_links = ("thumb", "title")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "description")

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(Mantra)
class MantraAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "name", "slug", "is_active", "order")
    list_editable = ("is_active", "order")
    list_display_links = ("thumb", "name")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "short_description")
    fieldsets = (
        (None, {"fields": ("name", "slug", "image", "short_description", "order", "is_active")}),
        ("About", {"fields": ("about_title", "about_text")}),
        ("Mantra text", {"fields": ("text_english", "text_tamil", "text_hindi")}),
    )

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(GalleryImage)
class GalleryImageAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "is_featured", "order")
    list_editable = ("is_featured", "order")
    list_display_links = ("thumb", "title")

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(GalleryVideo)
class GalleryVideoAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "duration", "show_on_home", "order")
    list_editable = ("show_on_home", "order")
    list_display_links = ("thumb", "title")

    def thumb(self, obj):
        return self.thumb_html(obj.thumbnail)

    thumb.short_description = "Thumbnail"


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "review_date", "rating", "is_active", "order")
    list_editable = ("is_active", "order")
    search_fields = ("name", "text")


@admin.register(Location)
class LocationAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "name", "city", "is_primary", "order")
    list_editable = ("is_primary", "order")
    list_display_links = ("thumb", "name")

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(CeremonyGroup)
class CeremonyGroupAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "image_position", "order")
    list_editable = ("order",)
    list_display_links = ("thumb", "title")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [CeremonyItemInline]

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(KumbhaType)
class KumbhaTypeAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "order")
    list_editable = ("order",)
    list_display_links = ("thumb", "title")

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(KumbhaProcessStep)
class KumbhaProcessStepAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "order")
    list_editable = ("order",)
    list_display_links = ("thumb", "title")

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(VedicPrinciple)
class VedicPrincipleAdmin(ImagePreviewMixin, admin.ModelAdmin):
    list_display = ("thumb", "title", "order")
    list_editable = ("order",)
    list_display_links = ("thumb", "title")

    def thumb(self, obj):
        return self.thumb_html(obj.image)

    thumb.short_description = "Image"


@admin.register(AboutHighlight)
class AboutHighlightAdmin(admin.ModelAdmin):
    list_display = ("title", "order")
    list_editable = ("order",)
