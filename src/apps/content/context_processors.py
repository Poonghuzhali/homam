from .models import NavigationLink, PageSEO, PageSection, SiteSetting


def site_context(request):
    cart = request.session.get("cart", {})
    count = sum(int(item.get("qty", 1)) for item in cart.values())
    try:
        settings_obj = SiteSetting.get_solo()
    except Exception:
        settings_obj = None
    links = NavigationLink.objects.filter(is_active=True)
    seo = PageSEO.objects.filter(path=request.path, is_active=True).first()
    page = request.resolver_match.url_name if request.resolver_match else ""
    section_states = {section.key: section for section in PageSection.objects.filter(page=page)}
    return {
        "site": settings_obj,
        "page_seo": seo,
        "section_states": section_states,
        "cart_count": count,
        "nav_items": [link for link in links if link.area == NavigationLink.Area.HEADER],
        "footer_quick_links": [link for link in links if link.area == NavigationLink.Area.FOOTER_QUICK],
        "footer_more_links": [link for link in links if link.area == NavigationLink.Area.FOOTER_MORE],
    }
