from django.db import models
from django.urls import reverse
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="categories/", blank=True, null=True, help_text="Homepage tile image")
    tile_title = models.CharField(max_length=80, blank=True, help_text="Optional homepage title (defaults to name)")
    tile_button = models.CharField(max_length=80, blank=True, help_text="Homepage tile button label")
    tile_link = models.CharField(max_length=200, blank=True, help_text="Optional homepage link, e.g. /ceremonies/")
    icon = models.CharField(max_length=8, default="🔥")
    order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False, help_text="Show on homepage Our Services")

    class Meta:
        ordering = ["order", "name"]
        verbose_name = "Category (service tile)"
        verbose_name_plural = "Categories (homepage Our Services)"

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('catalog:services')}?category={self.slug}"


class Service(models.Model):
    class Mode(models.TextChoices):
        BOTH = "both", "Online & Offline"
        ONLINE = "online", "Online"
        OFFLINE = "offline", "Offline"

    name = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    sku = models.CharField(max_length=40, blank=True)
    categories = models.ManyToManyField(Category, related_name="services", blank=True)
    short_description = models.CharField(max_length=300, blank=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    price_min = models.DecimalField(max_digits=10, decimal_places=2)
    price_max = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    mode = models.CharField(max_length=16, choices=Mode.choices, default=Mode.BOTH)
    location_label = models.CharField(max_length=120, blank=True, default="Chennai, Tamil Nadu")
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_online_pooja = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("catalog:service_detail", args=[self.slug])

    @property
    def price_display(self):
        if self.price_max and self.price_max != self.price_min:
            return f"₹{self._fmt(self.price_min)} – ₹{self._fmt(self.price_max)}"
        return f"₹{self._fmt(self.price_min)}"

    @property
    def display_price(self):
        return self.price_min

    @staticmethod
    def _fmt(value):
        number = int(value) if value == int(value) else value
        return f"{number:,}"

    @property
    def is_online(self):
        return self.mode in (self.Mode.BOTH, self.Mode.ONLINE)

    @property
    def is_offline(self):
        return self.mode in (self.Mode.BOTH, self.Mode.OFFLINE)


class ServiceBenefit(models.Model):
    service = models.ForeignKey(Service, related_name="benefits", on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    icon = models.CharField(
        max_length=40,
        default="lotus",
        help_text="lotus, shield, flame, harmony, star, heart",
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"{self.service.name} — {self.title}"


class PanditOption(models.Model):
    service = models.ForeignKey(Service, related_name="pandit_options", on_delete=models.CASCADE)
    label = models.CharField(max_length=80)
    pandit_count = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ["pandit_count"]

    def __str__(self):
        return f"{self.service.name} — {self.label} (₹{self.price})"
