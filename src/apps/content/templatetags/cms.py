from django import template
from django.templatetags.static import static
from django.utils.html import conditional_escape
from django.utils.safestring import mark_safe
from types import SimpleNamespace

register = template.Library()


@register.simple_tag(takes_context=True)
def query_replace(context, key, value="", toggle=False):
    """Return encoded GET query string with one key replaced (or toggled off)."""
    request = context.get("request")
    params = request.GET.copy() if request else {}
    if toggle and str(params.get(key, "")) == str(value):
        params.pop(key, None)
    elif value in (None, ""):
        params.pop(key, None)
    else:
        params[key] = str(value)
    if key != "page":
        params.pop("page", None)
    return params.urlencode()


@register.filter
def email_break(value):
    text = (value or "").strip()
    if "@" in text:
        local, domain = text.split("@", 1)
        return mark_safe(f"{conditional_escape(local)}@<wbr>{conditional_escape(domain)}")
    return conditional_escape(text)


@register.simple_tag(takes_context=True)
def page_section(context, key):
    return context.get("section_states", {}).get(
        key, SimpleNamespace(is_visible=True, order=0)
    )


@register.simple_tag
def split_heading(value):
    text = (value or "").strip()
    if "\n" in text:
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        if len(lines) >= 2:
            return mark_safe(
                f"<span>{conditional_escape(lines[0])}</span> "
                f"<b>{conditional_escape(' '.join(lines[1:]))}</b>"
            )
    words = text.rsplit(" ", 1)
    if len(words) == 1:
        return mark_safe(f"<b>{conditional_escape(words[0])}</b>")
    return mark_safe(
        f"<span>{conditional_escape(words[0])}</span> "
        f"<b>{conditional_escape(words[1])}</b>"
    )

_ICON_ALIASES = {
    "homam": "flame",
    "poojas": "bell",
    "ceremonies": "temple",
    "pariharam": "parihara",
    "flame": "flame",
    "bell": "bell",
    "temple": "temple",
    "parihara": "parihara",
    "prayer": "prayer",
    "lotus": "lotus",
    "heart_hand": "heart_hand",
    "heart-hand": "heart_hand",
    "kalash": "kalash",
    "book": "book",
    "diya": "diya",
    "lamp": "diya",
    "vedic": "vedic",
    "priests": "priests",
    "priest": "priests",
    "online": "online",
    "globe": "globe",
    "shield": "shield",
    "leaf": "leaf",
    "plant": "plant",
    "shop": "shop",
    "users": "users",
    "om": "om",
    "guru": "guru",
    "gift": "gift",
    "video": "video",
    "coins": "coins",
    "pin": "pin",
    "envelope": "envelope",
    "phone": "phone",
    "user": "user",
    "star": "star",
    "calendar": "calendar",
    "message": "message",
    "heart": "heart",
    "home": "home",
    "hotel": "hotel",
    "diamond": "diamond",
    "baby": "baby",
    "scroll": "scroll",
    "sparkle": "sparkle",
    "🔥": "flame",
    "🙏": "bell",
    "🛕": "temple",
    "✨": "parihara",
    "🌿": "leaf",
    "🪷": "plant",
    "👥": "priests",
    "🏪": "shop",
    "🌍": "globe",
    "🌐": "globe",
    "🛡": "shield",
}


def resolve_site_icon_name(value, slug=None):
    if slug and slug in _ICON_ALIASES:
        return _ICON_ALIASES[slug]
    key = (value or "").strip().lower()
    return _ICON_ALIASES.get(key, key if key in set(_ICON_ALIASES.values()) else "flame")


_TRADITIONS_SOLID_ALIASES = {
    "leaf": "plant",
    "online": "shop",
    "flame": "plant",
}


@register.inclusion_tag("includes/site_icon.html")
def site_icon(value, slug=None, css_class="", solid=False):
    name = resolve_site_icon_name(value, slug=slug)
    if solid:
        name = _TRADITIONS_SOLID_ALIASES.get(name, name)
    return {"name": name, "class": css_class, "solid": solid}


@register.simple_tag
def highlight_phrase(text, phrase):
    text = text or ""
    phrase = phrase or ""
    if phrase and phrase in text:
        before, after = text.split(phrase, 1)
        return mark_safe(
            f"{conditional_escape(before)}"
            f'<span class="phrase-gold">{conditional_escape(phrase)}</span>'
            f"{conditional_escape(after)}"
        )
    return mark_safe(conditional_escape(text))


@register.simple_tag
def contact_hero_heading(title):
    title = title or "Let's Begin Your Divine Journey"
    phrase = "Divine Journey"
    if phrase in title:
        lead = conditional_escape(title.replace(phrase, "").strip())
        return mark_safe(f'{lead} <span class="phrase-maroon">{conditional_escape(phrase)}</span>')
    return mark_safe(conditional_escape(title))


@register.simple_tag
def hero_title_html(title, overlay_style=""):
    text = (title or "").strip()
    if overlay_style == "maroon" and text.endswith(" Homam"):
        lead = text[: -len(" Homam")].strip()
        return mark_safe(f"{conditional_escape(lead)}<br>Homam")
    return mark_safe(conditional_escape(text))


@register.simple_tag
def cms_img(site, field, fallback=""):
    if site:
        file = getattr(site, field, None)
        if file:
            try:
                return file.url
            except ValueError:
                pass
    return static(fallback) if fallback else ""
