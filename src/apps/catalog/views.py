from decimal import Decimal

from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Service


def _filter_services(request, qs):
    search = request.GET.get("q", "").strip()
    categories = request.GET.getlist("category")
    mode = request.GET.get("mode", "")
    sort = request.GET.get("sort", "default")
    price_min = request.GET.get("min")
    price_max = request.GET.get("max")

    if search:
        qs = qs.filter(Q(name__icontains=search) | Q(short_description__icontains=search) | Q(description__icontains=search))
    if categories:
        slugs = [slug for value in categories for slug in value.split(",") if slug]
        if slugs:
            qs = qs.filter(categories__slug__in=slugs).distinct()
    if mode == "online":
        qs = qs.filter(mode__in=[Service.Mode.ONLINE, Service.Mode.BOTH])
    elif mode == "offline":
        qs = qs.filter(mode__in=[Service.Mode.OFFLINE, Service.Mode.BOTH])
    try:
        if price_min:
            qs = qs.filter(price_min__gte=Decimal(price_min))
        if price_max:
            qs = qs.filter(price_min__lte=Decimal(price_max))
    except Exception:
        pass

    if sort == "price_low":
        qs = qs.order_by("price_min")
    elif sort == "price_high":
        qs = qs.order_by("-price_min")
    elif sort == "name":
        qs = qs.order_by("name")
    else:
        qs = qs.order_by("order", "name")
    return qs


def services_list(request):
    qs = _filter_services(request, Service.objects.filter(is_active=True))
    paginator = Paginator(qs, 6)
    page = paginator.get_page(request.GET.get("page") or 1)
    categories = Category.objects.all()
    selected = [slug for value in request.GET.getlist("category") for slug in value.split(",") if slug]
    return render(
        request,
        "catalog/services.html",
        {
            "page_obj": page,
            "services": page.object_list,
            "categories": categories,
            "selected_categories": selected,
            "total_count": paginator.count,
            "hero_title": "Explore Our Services",
            "hero_subtitle": "Sacred Homam, Pooja and Vedic Services for your spiritual well-being",
        },
    )


def online_pooja(request):
    qs = Service.objects.filter(is_active=True).filter(Q(is_online_pooja=True) | Q(mode__in=[Service.Mode.ONLINE, Service.Mode.BOTH]))
    qs = _filter_services(request, qs)
    paginator = Paginator(qs, 6)
    page = paginator.get_page(request.GET.get("page") or 1)
    categories = Category.objects.all()
    return render(
        request,
        "catalog/online_pooja.html",
        {
            "page_obj": page,
            "services": page.object_list,
            "categories": categories,
            "total_count": paginator.count,
        },
    )


def service_detail(request, slug):
    service = get_object_or_404(Service, slug=slug, is_active=True)
    related = Service.objects.filter(is_active=True).exclude(pk=service.pk)[:3]
    return render(request, "catalog/service_detail.html", {"service": service, "related": related})
