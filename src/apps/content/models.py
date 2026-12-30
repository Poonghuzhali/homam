from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class SiteSetting(models.Model):
    site_name = models.CharField(max_length=120, default="Homam & Pooja Service")
    brand_name = models.CharField(max_length=80, default="SHASTRIGAL")
    tagline = models.CharField(max_length=200, default="Vedic Wisdom... Divine Blessings...")
    footer_quick_title = models.CharField(max_length=80, default="Quick Links")
    footer_more_title = models.CharField(max_length=80, default="More Links")
    footer_contact_title = models.CharField(max_length=80, default="Contact Us")
    footer_copyright = models.CharField(max_length=240, default="© 2024 Shastrigal. All Rights Reserved. | Powered by Devotion & Tradition")
    phone_primary = models.CharField(max_length=30, default="+91 8825758721")
    phone_secondary = models.CharField(max_length=30, default="+91 98415 58766")
    email = models.EmailField(default="sesha.sathya@gmail.com")
    address = models.TextField(
        default="Homam & Pooja Services, Shivalaya No 82 A Dhenupuri Housing Colony, Anjaneyar Kovil Street, Madambakkam, Chennai 600126"
    )
    map_embed_url = models.URLField(
        max_length=500,
        blank=True,
        default="https://maps.google.com/maps?q=Madambakkam,Chennai&t=&z=14&ie=UTF8&iwloc=&output=embed",
    )
    instagram = models.URLField(blank=True, default="#")
    facebook = models.URLField(blank=True, default="#")
    youtube = models.URLField(blank=True, default="#")
    logo = models.ImageField(upload_to="brand/", blank=True, null=True)
    homams_count = models.PositiveIntegerField(default=2580)
    poojas_count = models.PositiveIntegerField(default=3580)
    ceremonies_count = models.PositiveIntegerField(default=365)
    kumbhabhishekam_count = models.PositiveIntegerField(default=308)
    google_rating = models.DecimalField(max_digits=3, decimal_places=1, default=5.0)
    review_count = models.PositiveIntegerField(default=9)
    footer_diya = models.ImageField(upload_to="brand/", blank=True, null=True, help_text="Lamp shown on the footer")
    gopuram_image = models.ImageField(upload_to="brand/", blank=True, null=True, help_text="Temple silhouette used on banners")

    traditions_title = models.CharField(max_length=200, default="Bringing Ancient Vedic Traditions Closer to Every Home")
    traditions_text = models.TextField(
        default="Distance should never be a barrier to devotion. S.N. Homam & Pooja Services makes traditional Vedic rituals accessible through online Homam and Pooja arrangements for devotees across the world. From sacred fire rituals to special poojas and religious ceremonies, we help you participate in meaningful spiritual practices with the guidance of experienced priests."
    )
    traditions_image = models.ImageField(upload_to="home/", blank=True, null=True)
    traditions_button = models.CharField(max_length=40, default="Learn More")

    services_title = models.CharField(max_length=100, default="Our Services")
    services_subtitle = models.CharField(max_length=180, default="Explore Our Sacred Vedic Services")
    approach_title = models.CharField(max_length=120, default="Our Devotional Approach")
    approach_subtitle = models.CharField(max_length=240, default="Every sacred ritual begins with devotion and follows the path of Vedic tradition.")
    trust_title = models.CharField(max_length=180, default="Tradition, Devotion & Trust in Every Ritual")
    trust_subtitle = models.CharField(max_length=240, default="We are committed to preserving the authenticity of Vedic traditions while making sacred rituals accessible worldwide.")
    videos_title = models.CharField(max_length=160, default="Watch Our Pooja & Homam Videos")
    videos_subtitle = models.CharField(max_length=240, default="Explore our traditional Vedic rituals and spiritual ceremonies through videos.")
    videos_button = models.CharField(max_length=80, default="Watch More on Youtube")
    reviews_title = models.CharField(max_length=120, default="Our Google Reviews")
    worldwide_button = models.CharField(max_length=80, default="Explore Online Pooja")
    worldwide_pill_one = models.CharField(max_length=80, default="Worldwide Services")
    worldwide_pill_two = models.CharField(max_length=80, default="Authentic Vedic Rituals")
    worldwide_pill_three = models.CharField(max_length=80, default="Trusted Priests")
    stats_label_one = models.CharField(max_length=60, default="Homam")
    stats_label_two = models.CharField(max_length=60, default="Rituals")
    stats_label_three = models.CharField(max_length=60, default="Clients")
    stats_label_four = models.CharField(max_length=60, default="Online Pooja")

    worldwide_title = models.CharField(max_length=120, default="Online Pooja Worldwide")
    worldwide_text = models.TextField(
        default="Connect with our Vedic services from anywhere in the world and experience the divine blessings."
    )
    worldwide_image = models.ImageField(upload_to="home/", blank=True, null=True)

    journey_title = models.CharField(max_length=120, default="Begin Your Homam Journey")
    journey_text = models.CharField(max_length=200, default="Choose from our traditional Homam services")
    journey_price_label = models.CharField(max_length=40, default="Starting from")
    journey_price = models.CharField(max_length=20, default="₹11,000")
    journey_button = models.CharField(max_length=60, default="Explore Homam Pricing")
    journey_diya = models.ImageField(upload_to="home/", blank=True, null=True)
    preserve_title = models.CharField(max_length=160, default="Preserving Sacred Traditions for Generations")
    preserve_text = models.TextField(
        default="The Vedas are the foundation of our spiritual practices. We follow traditional Vedic methods to conduct Homam, Pooja and other sacred ceremonies."
    )
    vedas_image = models.ImageField(upload_to="home/", blank=True, null=True)

    help_title = models.CharField(max_length=160, default="Need Help with Homam or Pooja?")
    help_text = models.CharField(max_length=240, default="Connect with our team for guidance about Homam, Pooja and Vedic services.")
    help_image = models.ImageField(upload_to="home/", blank=True, null=True)
    contact_consult_image = models.ImageField(upload_to="contact/", blank=True, null=True)
    help_button = models.CharField(max_length=40, default="Contact Us")

    banner_services = models.ImageField(upload_to="banners/", blank=True, null=True)
    banner_events = models.ImageField(upload_to="banners/", blank=True, null=True)
    banner_mantras = models.ImageField(upload_to="banners/", blank=True, null=True)
    banner_online_pooja = models.ImageField(upload_to="banners/", blank=True, null=True)
    banner_locations = models.ImageField(upload_to="banners/", blank=True, null=True)
    banner_gallery = models.ImageField(upload_to="banners/", blank=True, null=True)
    services_page_title = models.CharField(max_length=160, default="Explore Our Services")
    services_page_intro = models.CharField(max_length=240, default="Sacred Homam, Pooja and Vedic Services for your spiritual well-being")
    online_page_title = models.CharField(max_length=120, default="Online Pooja")
    online_page_intro = models.CharField(max_length=240, default="Explore our online pooja offerings and choose the rituals you wish to perform.")
    events_page_title = models.CharField(max_length=120, default="Upcoming Events")
    events_page_intro = models.CharField(max_length=240, default="Join our divine events and experience the blessings of the Almighty")
    mantras_page_title = models.CharField(max_length=120, default="Divine Mantras")
    mantras_page_intro = models.CharField(max_length=240, default="Explore sacred mantras dedicated to powerful deities and embrace the wisdom of devotional chanting.")
    gallery_page_title = models.CharField(max_length=160, default="Sacred Moments, Beautiful Memories")
    gallery_page_intro = models.CharField(max_length=240, default="A visual collection of our Homam, Pooja and Vedic traditions.")
    gallery_photos_title = models.CharField(max_length=120, default="Captured Moments")
    gallery_videos_title = models.CharField(max_length=120, default="Behind the Sacred Moments")
    locations_page_title = models.CharField(max_length=120, default="Our Locations")
    locations_find_title = models.CharField(max_length=120, default="Find Us in Madambakkam")
    about_principles_title = models.CharField(max_length=120, default="Our Vedic Principles")
    about_principles_intro = models.CharField(max_length=240, default="Our services are rooted in the timeless wisdom of the Vedas and guided by traditional Vedic practices.")
    kumbha_types_title = models.CharField(max_length=120, default="Types of Kumbhabhishekam")
    kumbha_process_title = models.CharField(max_length=120, default="Basic Process of Kumbhabhishekam")
    assistance_title = models.CharField(max_length=120, default="Need Assistance?")
    assistance_text = models.CharField(max_length=240, default="Our team is here to help you with any service-related queries.")
    assistance_button = models.CharField(max_length=80, default="Contact Us")
    cart_title = models.CharField(max_length=120, default="Your Cart")
    checkout_title = models.CharField(max_length=120, default="Ritual Checkout")
    checkout_intro = models.CharField(max_length=240, default="Enter your Sankalpam details for the Vedic priests and choose your preferred payment method.")
    success_title = models.CharField(max_length=120, default="Payment Successful!")

    about_eyebrow = models.CharField(max_length=80, default="ABOUT SHASTRIGAL")
    about_title = models.CharField(max_length=160, default="S.N. Homam & Pooja Services")
    about_subtitle = models.TextField(
        default="Preserving the essence of traditional Vedic rituals and making sacred religious practices accessible to devotees across the world through online services."
    )
    who_we_are_title = models.CharField(max_length=80, default="Who We Are")
    who_we_are_text = models.TextField(
        default="S.N. Homam & Pooja Services is dedicated to preserving the ancient Vedic traditions and bringing the divine grace to devotees worldwide. We offer authentic Homam, Pooja and religious ceremony services through online arrangements, performed by experienced Vedic priests with devotion and sincerity."
    )
    purpose_title = models.CharField(max_length=80, default="Our Purpose")
    purpose_text = models.TextField(
        default="Our primary purpose is to preserve the sanctity of Vedic rituals and make them accessible to devotees everywhere. Through our online Homam and Pooja services, we strive to:"
    )
    purpose_points = models.TextField(
        default="Uphold traditional Vedic practices\nProvide spiritual services globally\nSpread the divine blessings through authentic rituals",
        help_text="One point per line",
    )
    purpose_image = models.ImageField(upload_to="about/", blank=True, null=True)
    commitment_title = models.CharField(max_length=120, default="Our Commitment to Devotees")
    commitment_text = models.TextField(
        default="We are committed to serving devotees across the globe with dedication and care. Our online platform ensures that you can participate in sacred rituals from anywhere in the world, with proper guidance and support from experienced priests."
    )
    commitment_image = models.ImageField(upload_to="about/", blank=True, null=True)
    about_cta_title = models.CharField(max_length=160, default="Stay Connected with Our Tradition")
    about_cta_text = models.CharField(max_length=240, default="Let us help you experience the divine through authentic Vedic rituals.")

    ceremonies_title = models.CharField(max_length=80, default="Ceremonies")
    ceremonies_intro = models.TextField(
        default="At Shastrigal, we perform a wide range of traditional Vedic ceremonies with precision, devotion and authenticity. Rooted in ancient scriptures and guided by experienced Vedic priests, our ceremonies are designed to bring divine blessings, remove obstacles, and ensure prosperity in every stage of life."
    )
    ceremonies_hero = models.ImageField(upload_to="ceremonies/", blank=True, null=True)
    special_occasion_title = models.CharField(max_length=120, default="Special Occasion Ceremonies")
    special_occasion_text = models.TextField(
        default="Celebrate festivals and special days with traditional rituals performed by experienced Shastrigals."
    )
    special_occasion_image = models.ImageField(upload_to="ceremonies/", blank=True, null=True)

    kumbha_title = models.CharField(max_length=160, default="Kumbhabhishekam Services by Shastrigal")
    kumbha_intro = models.TextField(
        default="Kumbhabhishekam is one of the most sacred temple rituals performed to energise and consecrate a temple. The Temple Consecration Ceremony is conducted through powerful Vedic chants, homams, and sacred fluids that renew the spiritual energy of the deity.\n\nAt Shastrigal, experienced priests perform traditional Temple Kumbhabhishekam ceremonies according to authentic Agama and Vedic procedures."
    )
    kumbha_hero = models.ImageField(upload_to="kumbha/", blank=True, null=True)
    kumbha_types_intro = models.CharField(
        max_length=500,
        default="Kumbhabhishekam is an important Temple Re-Consecration ritual performed to energise and restore the spiritual power of a temple.",
    )
    prana_title = models.CharField(max_length=160, default="Prana Pradishtai by Shastrigal")
    prana_text = models.TextField(
        default="Prana Pradishtai is one of the most sacred rituals performed during the installation of a deity in a temple or home shrine. This ritual is a vital part of the Temple Consecration Ceremony, where divine life-energy is invoked into the idol so that it becomes spiritually energised."
    )
    prana_image = models.ImageField(upload_to="kumbha/", blank=True, null=True)
    kumbha_form_title = models.CharField(max_length=160, default="Planning a Kumbhabhishekam Ceremony?")
    kumbha_form_text = models.TextField(
        default="Connect with Shastrigal to discuss your temple consecration requirements and ceremony arrangements."
    )

    contact_eyebrow = models.CharField(max_length=40, default="GET IN TOUCH")
    contact_title = models.CharField(max_length=160, default="Let's Begin Your Divine Journey")
    contact_subtitle = models.CharField(max_length=200, default="Schedule a free consultation with our expert team.")
    consult_title = models.CharField(max_length=120, default="Schedule a Free Consultation")
    consult_text = models.TextField(
        default="Share your requirements with us. Our team will get back to you with the best solutions."
    )

    class Meta:
        verbose_name = "Website content & images"
        verbose_name_plural = "Website content & images"

    def __str__(self):
        return self.site_name

    @classmethod
    def get_solo(cls):
        obj = cls.objects.first()
        if obj:
            return obj
        return cls.objects.create()

    def purpose_point_list(self):
        return [line.strip() for line in (self.purpose_points or "").splitlines() if line.strip()]

    def img_url(self, field, fallback=""):
        file = getattr(self, field, None)
        if file:
            return file.url
        return fallback


class HeroSlide(models.Model):
    mantra = models.CharField(max_length=160, blank=True)
    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=300, blank=True)
    button_text = models.CharField(max_length=60, default="Book Homam")
    button_link = models.CharField(max_length=200, default="/services/")
    image = models.ImageField(upload_to="hero/", blank=True, null=True)
    overlay_style = models.CharField(
        max_length=20,
        default="dark",
        choices=[("dark", "Dark overlay"), ("maroon", "Maroon panel"), ("full", "Full artwork (no text overlay)")],
    )
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class ApproachCard(models.Model):
    title = models.CharField(max_length=80)
    description = models.TextField()
    image = models.ImageField(
        upload_to="approach/",
        blank=True,
        null=True,
        help_text="Photo at the top of this card on the homepage (Our Devotional Approach).",
    )
    icon = models.CharField(max_length=40, default="lotus")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Approach card (homepage)"
        verbose_name_plural = "Approach cards (homepage)"

    def __str__(self):
        return self.title


class TrustPoint(models.Model):
    icon = models.CharField(max_length=40, default="prayer", help_text="Icon key, e.g. prayer, priests, globe, leaf")
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class Event(models.Model):
    title = models.CharField(max_length=220)
    slug = models.SlugField(max_length=240, unique=True, blank=True)
    badge = models.CharField(max_length=80, default="Online Pooja Event")
    description = models.TextField()
    image = models.ImageField(upload_to="events/", blank=True, null=True)
    event_date = models.DateField(blank=True, null=True)
    cta_text = models.CharField(max_length=40, default="BOOK NOW")
    cta_link = models.CharField(max_length=200, default="/contact/")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-event_date"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)[:240]
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("content:events")


class Mantra(models.Model):
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True, blank=True)
    short_description = models.TextField()
    about_title = models.CharField(max_length=160, blank=True)
    about_text = models.TextField(blank=True)
    image = models.ImageField(upload_to="mantras/", blank=True, null=True)
    text_english = models.TextField(blank=True)
    text_tamil = models.TextField(blank=True)
    text_hindi = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("content:mantra_detail", args=[self.slug])


class GalleryImage(models.Model):
    title = models.CharField(max_length=120, blank=True)
    image = models.ImageField(upload_to="gallery/", blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title or f"Gallery image {self.pk}"


class GalleryVideo(models.Model):
    title = models.CharField(max_length=160, default="Vedic Agni Homam Ceremony")
    thumbnail = models.ImageField(upload_to="videos/", blank=True, null=True)
    video_url = models.URLField(blank=True)
    duration = models.CharField(max_length=20, default="2:45")
    show_on_home = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class Testimonial(models.Model):
    name = models.CharField(max_length=80)
    review_date = models.CharField(max_length=40, blank=True)
    rating = models.PositiveSmallIntegerField(default=5)
    text = models.TextField()
    initial = models.CharField(max_length=3, blank=True)
    avatar_color = models.CharField(max_length=16, default="#9B0E07")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.initial:
            parts = self.name.split()
            self.initial = "".join(p[0] for p in parts[:2]).upper()
        super().save(*args, **kwargs)


class Location(models.Model):
    name = models.CharField(max_length=160)
    city = models.CharField(max_length=80)
    state = models.CharField(max_length=80, default="Tamil Nadu")
    address = models.TextField()
    phone = models.CharField(max_length=40, blank=True)
    image = models.ImageField(upload_to="locations/", blank=True, null=True)
    is_primary = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.name} — {self.city}"


class CeremonyGroup(models.Model):
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField()
    image = models.ImageField(upload_to="ceremonies/", blank=True, null=True)
    image_position = models.CharField(
        max_length=10,
        choices=[("left", "Image left"), ("right", "Image right")],
        default="left",
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)


class CeremonyItem(models.Model):
    group = models.ForeignKey(CeremonyGroup, related_name="items", on_delete=models.CASCADE)
    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=160, blank=True)
    icon = models.CharField(max_length=40, default="lotus")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class KumbhaType(models.Model):
    title = models.CharField(max_length=160)
    description = models.TextField()
    image = models.ImageField(upload_to="kumbha/", blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Kumbhabhishekam type"

    def __str__(self):
        return self.title


class KumbhaProcessStep(models.Model):
    title = models.CharField(max_length=120)
    image = models.ImageField(upload_to="kumbha/process/", blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Kumbhabhishekam process step"

    def __str__(self):
        return f"{self.order}. {self.title}"


class VedicPrinciple(models.Model):
    title = models.CharField(max_length=80)
    image = models.ImageField(upload_to="about/", blank=True, null=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class AboutHighlight(models.Model):
    title = models.CharField(max_length=120)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return self.title


class HomeHighlight(models.Model):
    title = models.CharField(max_length=80)
    description = models.CharField(max_length=200, blank=True)
    icon = models.CharField(max_length=8, default="🔥")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "Homepage highlight"
        verbose_name_plural = "Homepage highlights"

    def __str__(self):
        return self.title


class HomePage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name = "Home page"
        verbose_name_plural = "01 - Home page"


class AboutPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name = "About page"
        verbose_name_plural = "02 - About page"


class CeremoniesPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name = "Ceremonies page"
        verbose_name_plural = "03 - Ceremonies page"


class KumbhaPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name = "Kumbhabhishekam page"
        verbose_name_plural = "04 - Kumbhabhishekam page"


class ContactPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name = "Contact page"
        verbose_name_plural = "05 - Contact page"


class PageBanners(SiteSetting):
    class Meta:
        proxy = True
        verbose_name = "Page banners"
        verbose_name_plural = "06 - Page banners"


class NavigationLink(models.Model):
    class Area(models.TextChoices):
        HEADER = "header", "Header"
        FOOTER_QUICK = "footer_quick", "Footer - quick links"
        FOOTER_MORE = "footer_more", "Footer - more links"

    area = models.CharField(max_length=20, choices=Area.choices)
    label = models.CharField(max_length=80)
    url = models.CharField(max_length=240, help_text="Internal path such as /services/ or a full https URL")
    order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["area", "order", "pk"]
        verbose_name = "Navigation and footer link"

    def __str__(self):
        return f"{self.get_area_display()}: {self.label}"


class PageSection(models.Model):
    class Theme(models.TextChoices):
        ORIGINAL = "original", "Original design"
        CREAM = "cream", "Cream"
        WHITE = "white", "White"
        MAROON = "maroon", "Maroon"

    class Spacing(models.TextChoices):
        ORIGINAL = "original", "Original design"
        COMPACT = "compact", "Compact"
        SPACIOUS = "spacious", "Spacious"

    page = models.CharField(max_length=40, default="home")
    key = models.SlugField(max_length=60)
    title = models.CharField(max_length=120)
    order = models.PositiveIntegerField(default=0)
    is_visible = models.BooleanField(default=True)
    theme = models.CharField(max_length=12, choices=Theme.choices, default=Theme.ORIGINAL)
    spacing = models.CharField(max_length=12, choices=Spacing.choices, default=Spacing.ORIGINAL)

    class Meta:
        ordering = ["page", "order", "pk"]
        unique_together = [("page", "key")]
        verbose_name = "Page section order and visibility"

    def __str__(self):
        return f"{self.page.title()} - {self.title}"


class PageSEO(models.Model):
    path = models.CharField(max_length=240, unique=True, help_text="Page path, such as /about/")
    title = models.CharField(max_length=180)
    description = models.CharField(max_length=300, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Page SEO"
        verbose_name_plural = "Page SEO titles and descriptions"

    def __str__(self):
        return self.path


class HeaderSettings(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "00 - Header"


class FooterSettings(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "99 - Footer"


class ServicesPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "Services page"


class OnlinePoojaPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "Online Pooja page"


class EventsPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "Events page"


class MantrasPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "Mantras page"


class GalleryPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "Gallery page"


class LocationsPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "Locations page"


class BookingPage(SiteSetting):
    class Meta:
        proxy = True
        verbose_name_plural = "Booking and checkout pages"
