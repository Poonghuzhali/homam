from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.catalog.models import Category, Service
from apps.inquiries.emails import send_inquiry_emails
from apps.inquiries.forms import InquiryForm
from apps.inquiries.models import ContactInquiry

from .models import (
    AboutHighlight,
    ApproachCard,
    CeremonyGroup,
    Event,
    GalleryImage,
    GalleryVideo,
    HeroSlide,
    HomeHighlight,
    PageSection,
    KumbhaProcessStep,
    KumbhaType,
    Location,
    Mantra,
    Testimonial,
    TrustPoint,
    VedicPrinciple,
)


HOME_SECTION_KEYS = (
    "hero", "purpose", "services", "worldwide", "statistics", "approach",
    "trust", "journey", "videos", "reviews", "help",
)


def home(request):
    sections = list(PageSection.objects.filter(page="home", is_visible=True).order_by("order", "pk"))
    if not PageSection.objects.filter(page="home").exists():
        sections = [PageSection(key=key, title=key.title(), order=n) for n, key in enumerate(HOME_SECTION_KEYS)]
    home_sections = [
        {"template": f"content/home_sections/{section.key}.html", "theme": section.theme, "spacing": section.spacing}
        for section in sections if section.key in HOME_SECTION_KEYS
    ]
    return render(
        request,
        "content/home.html",
        {
            "home_sections": home_sections,
            "slides": HeroSlide.objects.filter(is_active=True),
            "featured_categories": sorted(
                Category.objects.filter(is_featured=True),
                key=lambda c: {"homam": 0, "poojas": 1, "ceremonies": 2, "pariharam": 3}.get(c.slug, 9),
            ),
            "approach_cards": ApproachCard.objects.all()[:3],
            "trust_points": TrustPoint.objects.all()[:4],
            "home_highlights": HomeHighlight.objects.all()[:4],
            "videos": GalleryVideo.objects.filter(show_on_home=True)[:3],
            "testimonials": Testimonial.objects.filter(is_active=True),
            "featured_services": Service.objects.filter(is_active=True, is_featured=True)[:4],
        },
    )


def events(request):
    return render(request, "content/events.html", {"events": Event.objects.filter(is_active=True)})


def mantras(request):
    return render(request, "content/mantras.html", {"mantras": Mantra.objects.filter(is_active=True)})


def mantra_detail(request, slug):
    mantra = get_object_or_404(Mantra, slug=slug, is_active=True)
    return render(request, "content/mantra_detail.html", {"mantra": mantra})


def gallery(request):
    return render(
        request,
        "content/gallery.html",
        {
            "images": GalleryImage.objects.all(),
            "videos": GalleryVideo.objects.all(),
        },
    )


def about(request):
    return render(
        request,
        "content/about.html",
        {
            "principles": VedicPrinciple.objects.all(),
            "highlights": AboutHighlight.objects.all(),
        },
    )


def contact(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save(commit=False)
            inquiry.kind = ContactInquiry.Kind.CONTACT
            inquiry.save()
            send_inquiry_emails(inquiry)
            messages.success(request, "Your enquiry has been submitted. Our team will contact you shortly.")
            return redirect("content:contact")
    else:
        form = InquiryForm()
    return render(request, "content/contact.html", {"form": form})


def locations(request):
    return render(request, "content/locations.html", {"locations": Location.objects.all()})


def ceremonies(request):
    return render(request, "content/ceremonies.html", {"groups": CeremonyGroup.objects.prefetch_related("items")})


def kumbhabhishekam(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)
        if form.is_valid():
            inquiry = form.save(commit=False)
            inquiry.kind = ContactInquiry.Kind.KUMBHA
            inquiry.save()
            send_inquiry_emails(inquiry)
            messages.success(request, "Your Kumbhabhishekam enquiry has been received.")
            return redirect("content:kumbhabhishekam")
    else:
        form = InquiryForm()
    return render(
        request,
        "content/kumbhabhishekam.html",
        {
            "types": KumbhaType.objects.all(),
            "steps": KumbhaProcessStep.objects.all(),
            "form": form,
        },
    )
