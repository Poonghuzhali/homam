import shutil
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File
from django.core.management.base import BaseCommand

from apps.catalog.models import Category, PanditOption, Service, ServiceBenefit
from apps.content.models import (
    AboutHighlight,
    ApproachCard,
    CeremonyGroup,
    CeremonyItem,
    Event,
    GalleryImage,
    GalleryVideo,
    HeroSlide,
    HomeHighlight,
    KumbhaProcessStep,
    KumbhaType,
    Location,
    Mantra,
    SiteSetting,
    Testimonial,
    TrustPoint,
    VedicPrinciple,
)

ROOT = settings.ROOT_DIR
ASSETS = ROOT / "Homam"
STATIC_IMG = settings.BASE_DIR / "static" / "images"
MEDIA_ROOT = Path(settings.MEDIA_ROOT)


def find_asset(*needles):
    if not ASSETS.exists():
        return None
    needles = [n.lower() for n in needles]
    for path in ASSETS.iterdir():
        name = path.name.lower()
        if all(n in name for n in needles):
            return path
    return None


def copy_to(src, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src and Path(src).exists():
        shutil.copy2(src, dest)
        return dest
    return None


def attach(field, src_path, dest_name):
    if not src_path or not Path(src_path).exists():
        return
    dest = MEDIA_ROOT / dest_name
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_path, dest)
    with dest.open("rb") as fh:
        field.save(Path(dest_name).name, File(fh), save=False)


class Command(BaseCommand):
    help = "Load Homam & Pooja demo content, images and admin user"

    def handle(self, *args, **options):
        STATIC_IMG.mkdir(parents=True, exist_ok=True)
        MEDIA_ROOT.mkdir(parents=True, exist_ok=True)
        self.stdout.write("Copying images and seeding database...")
        self.copy_static_images()
        self.seed_settings()
        self.seed_slides()
        self.seed_categories_services()
        self.seed_home_blocks()
        self.seed_events()
        self.seed_mantras()
        self.seed_gallery()
        self.seed_about()
        self.seed_locations()
        self.seed_ceremonies()
        self.seed_kumbha()
        self.seed_admin()
        self.stdout.write(self.style.SUCCESS("Seed complete. Admin login: admin / admin123"))

    def copy_static_images(self):
        mapping = {
            "logo.webp": find_asset("homam-and-pooja-service-log"),
            "hero-ganesha.png": find_asset("golden ganesha temple glow"),
            "hero-maha.png": find_asset("maha ganapathi homam"),
            "hero-chandi.png": find_asset("chandi homam"),
            "traditions.jpg": find_asset("hindu homa ceremony") or find_asset("vedic homam in a sacred"),
            "service-homam.jpg": find_asset("golden temple fire ceremony") or find_asset("golden temple havan ritual"),
            "service-pooja.jpg": find_asset("golden havan in the temple") or find_asset("temple fire ritual in golden"),
            "service-ceremony.jpg": find_asset("crimson gold mandala") or find_asset("generated image 6 (1)"),
            "service-kumbha.jpg": find_asset("k1.png") or find_asset("k1"),
            "worldwide.png": find_asset("golden temple globe"),
            "diya.png": find_asset("ornate brass deepam with flowers"),
            "vedas.png": find_asset("vedic scriptures and brass"),
            "gopuram.png": find_asset("ornate golden temple gopuram cutout") or find_asset("gopuram fragment"),
            "help-band.jpg": find_asset("maroon pooja fire") or find_asset("ornate temple homam"),
            "hero-services.jpg": find_asset("golden temple havan") or find_asset("temple fire ritual"),
            "hero-events.jpg": find_asset("maroon pooja fire") or find_asset("elegant temple diya"),
            "hero-mantras.jpg": find_asset("golden lakshmi temple") or find_asset("radiant lotus goddess"),
            "approach-prayer.jpg": find_asset("devotee praying"),
            "approach-vedic.jpg": find_asset("generated image 1 (83)") or find_asset("hindu homa"),
            "approach-ritual.jpg": find_asset("generated image 1 (84)") or find_asset("golden havan ritual circle"),
            "purpose.png": find_asset("realistic vedic fire ritual"),
            "ab1.png": find_asset("ab1"),
            "ab2.png": find_asset("ab2"),
            "ab3.png": find_asset("ab3"),
            "ab4.png": find_asset("ab4"),
            "ceremony-hero.jpg": find_asset("vibrant hindu puja") or find_asset("hindu homa"),
            "kumbha-hero.jpg": find_asset("k1") or find_asset("temple"),
            "prana.jpg": find_asset("k2") or find_asset("k3"),
            "mantra-varahi.jpg": find_asset("radiant lotus goddess"),
            "gallery-main.jpg": find_asset("shas1") or find_asset("hindu homa"),
        }
        for dest, src in mapping.items():
            if src:
                copy_to(src, STATIC_IMG / dest)
                self.stdout.write(f"  static: {dest}")

    def seed_settings(self):
        site, _ = SiteSetting.objects.get_or_create(pk=1)
        site.site_name = "Homam & Pooja Service"
        site.brand_name = "SHASTRIGAL"
        site.tagline = "Vedic Wisdom... Divine Blessings..."
        site.phone_primary = "+91 8825758721"
        site.phone_secondary = "+91 98415 58766"
        site.email = "sesha.sathya@gmail.com"
        site.address = "Homam & Pooja Services, Shivalaya No 82 A Dhenupuri Housing Colony, Anjaneyar Kovil Street, Madambakkam, Chennai 600126"
        site.homams_count = 2580
        site.poojas_count = 3580
        site.ceremonies_count = 365
        site.kumbhabhishekam_count = 308
        logo = find_asset("homam-and-pooja-service-log")
        if logo and not site.logo:
            attach(site.logo, logo, "brand/logo.webp")
        cms_images = {
            "footer_diya": find_asset("ornate brass deepam with flowers"),
            "gopuram_image": find_asset("ornate golden temple gopuram cutout") or find_asset("gopuram fragment"),
            "traditions_image": find_asset("traditions-priest") or find_asset("hindu homa ceremony") or find_asset("vedic homam in a sacred"),
            "worldwide_image": find_asset("golden temple globe"),
            "journey_diya": find_asset("ornate brass deepam with flowers"),
            "vedas_image": find_asset("vedic scriptures and brass"),
            "help_image": find_asset("maroon pooja fire") or find_asset("ornate temple homam"),
            "banner_services": find_asset("golden temple havan") or find_asset("temple fire ritual"),
            "banner_events": find_asset("maroon pooja fire") or find_asset("elegant temple diya"),
            "banner_mantras": find_asset("golden lakshmi temple") or find_asset("radiant lotus goddess"),
            "banner_online_pooja": find_asset("maroon pooja fire") or find_asset("golden temple globe"),
            "banner_locations": find_asset("golden temple havan") or find_asset("k1"),
            "banner_gallery": find_asset("hindu homa"),
            "purpose_image": find_asset("realistic vedic fire ritual"),
            "commitment_image": find_asset("ab4"),
            "ceremonies_hero": find_asset("vibrant hindu puja") or find_asset("hindu homa"),
            "special_occasion_image": find_asset("radiant lotus goddess"),
            "kumbha_hero": find_asset("k1"),
            "prana_image": find_asset("k2") or find_asset("k3"),
        }
        for field, src in cms_images.items():
            if src and not getattr(site, field):
                attach(getattr(site, field), src, f"cms/{field}{Path(src).suffix}")
        site.save()

    def seed_slides(self):
        HeroSlide.objects.all().delete()
        slides = [
            {
                "mantra": "|| Om Sri Ganeshaya Namaha ||",
                "title": "Sri Lakshmi Ganapathi Homam",
                "subtitle": "Invoke the blessings of Lord Ganesha for removal of obstacles and success.",
                "button_text": "Book Homam",
                "overlay": "dark",
                "image": find_asset("hero lakshmi ganapathi") or find_asset("golden ganesha temple glow"),
            },
            {
                "mantra": "|| Om Sri Maha Ganapathaye Namaha ||",
                "title": "Maha Ganapathi Homam",
                "subtitle": "Experience the transformative power of Maha Ganapathi Homam, a spiritual ritual that removes obstacles and attracts prosperity.",
                "button_text": "Book Homam",
                "overlay": "maroon",
                "image": find_asset("hero maha ganapathi") or find_asset("maha ganapathi homam"),
            },
            {
                "mantra": "|| Om Sri Chandikayai Namaha ||",
                "title": "Chandi Homam",
                "subtitle": "A powerful Vedic fire ritual dedicated to Goddess Durga, invoking divine protection and removing obstacles, negative energies and evil influences.",
                "button_text": "Book Homam",
                "overlay": "dark",
                "image": find_asset("hero chandi") or find_asset("chandi homam"),
            },
        ]
        for i, data in enumerate(slides, start=1):
            slide = HeroSlide(
                mantra=data["mantra"],
                title=data["title"],
                subtitle=data["subtitle"],
                button_text=data["button_text"],
                button_link="/services/",
                overlay_style=data["overlay"],
                order=i,
            )
            if data["image"]:
                attach(slide.image, data["image"], f"hero/slide-{i}{Path(data['image']).suffix}")
            slide.save()

    def seed_categories_services(self):
        Category.objects.all().delete()
        names = [
            ("Homam", "homam", True, 1),
            ("Special Homam", "special-homam", False, 2),
            ("Monthly Homam", "monthly-homam", False, 3),
            ("Ceremonies", "ceremonies", True, 4),
            ("Pariharam", "pariharam", True, 5),
            ("Poojas", "poojas", True, 6),
            ("Japam", "japam", False, 7),
            ("Astrology Solutions", "astrology-solutions", False, 8),
            ("Kumbhabhishekam", "kumbhabhishekam", False, 9),
        ]
        cats = {}
        tile_meta = {
            "homam": {
                "tile_title": "Homam",
                "tile_link": "/services/?category=homam",
                "icon": "flame",
                "description": "Perform sacred fire rituals to seek divine blessings, peace, prosperity and well-being.",
                "image": find_asset("tile-homam") or find_asset("golden temple fire ceremony"),
            },
            "poojas": {
                "tile_title": "Poojas",
                "tile_link": "/online-pooja/",
                "icon": "bell",
                "description": "Participate in traditional Vedic poojas performed with devotion for your spiritual needs.",
                "image": find_asset("tile-poojas") or find_asset("golden havan in the temple"),
            },
            "ceremonies": {
                "tile_title": "Other Services",
                "tile_link": "/services/",
                "icon": "temple",
                "description": "Traditional ceremonies, Kumbhabhishekam and other sacred religious services.",
                "image": find_asset("tile-other-services") or find_asset("k1"),
            },
            "pariharam": {
                "tile_title": "Parihara Poojas",
                "tile_link": "/services/?category=pariharam",
                "icon": "parihara",
                "description": "Vedic remedy poojas performed based on astrologers' guidance to seek divine blessings.",
                "image": find_asset("tile-parihara") or find_asset("maroon pooja fire"),
            },
        }
        for name, slug, featured, order in names:
            meta = tile_meta.get(slug, {})
            cat = Category(
                name=name,
                slug=slug,
                is_featured=featured,
                order=order,
                tile_title=meta.get("tile_title", ""),
                tile_link=meta.get("tile_link", ""),
                icon=meta.get("icon", "flame"),
                description=meta.get("description", ""),
            )
            img = meta.get("image")
            if img:
                attach(cat.image, img, f"categories/{slug}{Path(img).suffix}")
            cat.save()
            cats[slug] = cat

        Service.objects.all().delete()
        catalog = [
            {
                "name": "Tripura Sundari Homam",
                "sku": "Homam-27-1",
                "cats": ["homam", "monthly-homam"],
                "short": "Sacred Vedic fire ritual dedicated to Goddess Tripura Sundari.",
                "desc": "Tripura Sundari Homam is a sacred Vedic fire ritual dedicated to Goddess Tripura Sundari, the divine embodiment of beauty, power, wisdom, and prosperity.\n\nPerformed with sacred mantras, ghee offerings, and Agni rituals, this homam helps remove obstacles, attract abundance, enhance personal strength, and bring harmony to all aspects of life.\n\nIt is especially recommended for individuals seeking spiritual growth, prosperity, success in personal and professional life, and overall well-being.\n\nBy invoking the divine grace of Tripura Sundari, this homam aligns one's energy with positivity, confidence, and divine protection, creating a balanced and prosperous life path.",
                "min": 11500,
                "max": 15500,
                "image": find_asset("radiant lotus goddess"),
                "benefits": ["Remove Obstacles", "Bring Harmony", "Attract Prosperity", "Divine Protection", "Enhance Well-being"],
                "online": True,
            },
            {
                "name": "Navagraha Homam",
                "sku": "Homam-09-1",
                "cats": ["homam", "pariharam"],
                "short": "Balance planetary influences through this sacred fire ritual.",
                "desc": "Navagraha Homam is performed to pacify the nine planetary deities and reduce the impact of unfavourable graha doshas. It brings harmony, career growth and mental peace.",
                "min": 11000,
                "max": 11000,
                "image": find_asset("navagraha homam"),
                "benefits": ["Planetary Peace", "Remove Doshas", "Career Growth", "Health & Harmony"],
                "online": True,
            },
            {
                "name": "Durga Homam",
                "sku": "Homam-03-1",
                "cats": ["homam", "special-homam"],
                "short": "Invoke Goddess Durga for protection and courage.",
                "desc": "Durga Homam invokes the fierce grace of the Goddess to destroy negativity, fear and obstacles while granting courage and victory.",
                "min": 11000,
                "max": 11000,
                "image": find_asset("radiant durga homam") or find_asset("radiant durga temple"),
                "benefits": ["Divine Protection", "Courage", "Remove Negativity"],
                "online": True,
            },
            {
                "name": "Swarna Akarshana Bhairava Homam",
                "sku": "Homam-18-1",
                "cats": ["homam", "special-homam"],
                "short": "Attract abundance and remove financial obstacles.",
                "desc": "This homam is dedicated to Swarna Akarshana Bhairava, worshipped for attracting wealth, opportunities and protection from losses.",
                "min": 11000,
                "max": 15500,
                "image": find_asset("swarna akarshana") or find_asset("bhairava"),
                "benefits": ["Attract Wealth", "Remove Blocks", "Stability"],
                "online": True,
            },
            {
                "name": "Shatru Samhara Homam",
                "sku": "Homam-21-1",
                "cats": ["homam", "pariharam"],
                "short": "Powerful ritual for protection from enemies and negative forces.",
                "desc": "Shatru Samhara Homam is performed to overcome enmity, legal troubles, unseen obstacles and negative energies.",
                "min": 11000,
                "max": 27000,
                "image": find_asset("shatru samhara homam ritual") or find_asset("shatru"),
                "benefits": ["Protection", "Victory", "Peace of Mind"],
                "online": True,
            },
            {
                "name": "Agora Veerabhadra Homam",
                "sku": "Homam-02-1",
                "cats": ["homam", "special-homam"],
                "short": "Fierce homam for strength, protection and removal of evil influences.",
                "desc": "Agora Veerabhadra Homam invokes the guardian energy of Lord Veerabhadra to destroy harmful forces and restore dharmic strength.",
                "min": 11000,
                "max": 15500,
                "image": find_asset("veerabhadra"),
                "benefits": ["Strength", "Protection", "Remove Fear"],
                "online": True,
            },
            {
                "name": "Ganapathi Homam",
                "sku": "Homam-01-1",
                "cats": ["homam", "poojas"],
                "short": "Remove obstacles and begin every venture with Lord Ganesha's blessings.",
                "desc": "Ganapathi Homam is the foremost Vedic fire ritual performed before any auspicious beginning. It removes obstacles and invites prosperity.",
                "min": 11000,
                "max": 11000,
                "image": find_asset("golden ganesha") or find_asset("ganesha temple"),
                "benefits": ["Remove Obstacles", "Success", "New Beginnings"],
                "online": True,
            },
            {
                "name": "Maha Mrityunjaya Homam",
                "sku": "Homam-12-1",
                "cats": ["homam", "pariharam"],
                "short": "For good health, longevity and protection from negative energies.",
                "desc": "Maha Mrityunjaya Homam is dedicated to Lord Shiva for healing, longevity and protection from untimely difficulties.",
                "min": 11000,
                "max": 11000,
                "image": find_asset("golden temple fire") or find_asset("golden havan ritual circle"),
                "benefits": ["Health", "Longevity", "Protection"],
                "online": False,
            },
            {
                "name": "Shatru Samhara Homam – Soora Samharam 2026 Sankalpam",
                "sku": "OP-2026-01",
                "cats": ["homam", "poojas"],
                "short": "Special Sankalpam for Soora Samharam 2026.",
                "desc": "Participate in the powerful Soora Samharam 2026 Sankalpam with live video and prasadam.",
                "min": 996,
                "max": 996,
                "image": find_asset("shatru-samhara-homam-soora") or find_asset("shatru"),
                "benefits": ["Protection", "Festival Blessings"],
                "online": True,
                "online_pooja": True,
            },
            {
                "name": "Lalitha Sahasranama Parayanam – Navaratri 2026",
                "sku": "OP-2026-02",
                "cats": ["poojas", "japam"],
                "short": "Sacred recitation of Lalitha Sahasranamam during Navaratri.",
                "desc": "Join the Navaratri 2026 Lalitha Sahasranama Parayanam performed by our Shastrigals.",
                "min": 199,
                "max": 199,
                "image": find_asset("radiant lotus") or find_asset("golden lakshmi"),
                "benefits": ["Devi Blessings", "Peace", "Prosperity"],
                "online": True,
                "online_pooja": True,
            },
            {
                "name": "Sani Peyarchi Homam",
                "sku": "Homam-19-1",
                "cats": ["homam", "astrology-solutions"],
                "short": "Special homam during Saturn transit for relief and stability.",
                "desc": "Performed to mitigate the challenging effects of Sani Peyarchi and to invite patience, discipline and gradual success.",
                "min": 1116,
                "max": 1116,
                "image": find_asset("navagraha") or find_asset("glowing vedic zodiac"),
                "benefits": ["Saturn Relief", "Stability", "Patience"],
                "online": True,
            },
            {
                "name": "Chandi Homam",
                "sku": "Homam-04-1",
                "cats": ["homam", "special-homam"],
                "short": "A powerful Vedic fire ritual dedicated to Goddess Durga.",
                "desc": "Chandi Homam invokes Durga for protection, removal of obstacles, negative energies and evil influences.",
                "min": 15500,
                "max": 21000,
                "image": find_asset("chandi homam") or find_asset("goddess durga"),
                "benefits": ["Protection", "Victory", "Remove Evil"],
                "online": True,
            },
        ]

        for i, item in enumerate(catalog, start=1):
            service = Service(
                name=item["name"],
                sku=item["sku"],
                short_description=item["short"],
                description=item["desc"],
                price_min=Decimal(item["min"]),
                price_max=Decimal(item["max"]),
                mode=Service.Mode.BOTH if item.get("online") else Service.Mode.OFFLINE,
                is_featured=i <= 4,
                is_online_pooja=item.get("online_pooja", item.get("online", False)),
                order=i,
                location_label="Chennai, Tamil Nadu" if i % 2 else "Coimbatore, Tamil Nadu",
            )
            if item["image"]:
                attach(service.image, item["image"], f"services/{i}{Path(item['image']).suffix}")
            service.save()
            for slug in item["cats"]:
                service.categories.add(cats[slug])
            for n, title in enumerate(item["benefits"], start=1):
                ServiceBenefit.objects.create(service=service, title=title, order=n)
            PanditOption.objects.create(service=service, label="1 Main Pandit", pandit_count=1, price=Decimal(item["min"]))
            if item["max"] != item["min"]:
                PanditOption.objects.create(service=service, label="2 Pandits", pandit_count=2, price=Decimal(item["max"]))

    def seed_home_blocks(self):
        HomeHighlight.objects.all().delete()
        for i, (title, desc, icon) in enumerate(
            [
                ("Traditional Vedic Practices", "", "plant"),
                ("Experienced Priests", "", "priests"),
                ("Convenient Online Services", "", "shop"),
                ("Worldwide Devotee Support", "", "globe"),
            ],
            start=1,
        ):
            HomeHighlight.objects.create(title=title, description=desc, icon=icon, order=i)

        ApproachCard.objects.all().delete()
        cards = [
            ("Devotee's Prayers", "Every sacred ritual begins with sincere prayers and devotion. Each prayer reflects the spiritual intentions and heartfelt wishes of devotees seeking divine blessings.", find_asset("devotee praying"), "prayer"),
            ("Vedic Preparation", "Traditional Vedic practices form the foundation of every sacred ritual. From preparation to observance, each procedure follows the principles of ancient Vedic traditions.", find_asset("hindu homa") or find_asset("generated image 1 (83)"), "kalash"),
            ("Sacred Rituals", "Sacred rituals carry the significance of generations-old spiritual traditions. They bring devotees closer to their faith through meaningful prayers, mantras and religious observances.", find_asset("golden temple fire") or find_asset("generated image 1 (84)"), "diya"),
        ]
        for i, (title, desc, img, icon) in enumerate(cards, start=1):
            card = ApproachCard(title=title, description=desc, icon=icon, order=i)
            if img:
                attach(card.image, img, f"approach/{i}{Path(img).suffix}")
            card.save()

        TrustPoint.objects.all().delete()
        for i, (title, desc) in enumerate(
            [
                ("Experienced Vedic Priests", "Shastrigals trained in traditional Pathashalas perform every ritual."),
                ("Live Video Sankalpam", "Join from anywhere with instant confirmation and live participation."),
                ("Transparent Pricing", "Clear packages starting from ₹11,000 with no hidden charges."),
                ("Prasadam Tracking", "Blessed offerings packed and delivered to your home."),
            ],
            start=1,
        ):
            TrustPoint.objects.create(title=title, description=desc, order=i)

        Testimonial.objects.all().delete()
        reviews = [
            ("Pradeesh S", "August 29, 2025", "Very good service; he clearly explained the significance and reasons behind performing this homam.", "#2f8f6b"),
            ("D Ph", "April 7, 2025", "Excellent Puja was done by the priests. I am so thankful that we all could participate in the Homam and it was done with proper Vedic Vidhi. I am really thankful.", "#9B0E07"),
            ("Bala Krishnan", "February 7, 2025", "The priest was respectful and performed the rituals well. They are punctual and cooperative. I would definitely recommend their service.", "#9B0E07"),
            ("Yalini", "1 year ago", "Exceptional Experience! We're thrilled with the outstanding service provided by Sastrigal for our Graha Pravesam ceremony! Punctual, knowledgeable, and clear explanations.", "#1d5c4a"),
            ("Priya", "2 years ago", "The way of approach is too good & we have fixed it two day before, it was arranged very well & the Pooja items were well planned and also on time.", "#7a2d4a"),
            ("Ram prathap", "2 years ago", "We have taken homam service. They did best in utmost all areas like by explaining all homa + mantras recite purpose. We booked 3 pandits.", "#9B0E07"),
            ("ST Rajesh", "2 years ago", "Ganapathi homam performed to our fullest satisfaction.", "#1d5c4a"),
            ("Baavna Ganesh", "2 years ago", "Mr.Sathya was very professional and answered all our queries on time. We had a great, delightful and satisfied experience overall!!! Thank You!", "#7a2d4a"),
            ("Karthik R", "October 18, 2025", "Authentic Vedic rituals performed with complete devotion. The priest guided us through every step of the online Homam. Highly recommend Shastrigal.", "#2f8f6b"),
        ]
        for i, (name, date, text, color) in enumerate(reviews, start=1):
            Testimonial.objects.create(name=name, review_date=date, text=text, avatar_color=color, order=i)

    def seed_events(self):
        Event.objects.all().delete()
        img = find_asset("radiant lotus") or find_asset("golden lakshmi")
        event = Event(
            title="48 Days of Divine Worship: Experience Online Pooja for Your Favourite Gods",
            badge="Online Pooja Event",
            description="Embark on a 48-Day Divine Worship Journey with Our Online Pooja Event! Join us for a 48-day virtual pooja experience dedicated to your favourite gods. Whether you're devoted to Lord Shiva, Goddess Lakshmi, Lord Ganesha, or any other deity, this event is designed to bring you closer to the divine from the comfort of your home.",
            cta_text="BOOK NOW",
            cta_link="/online-pooja/",
            order=1,
        )
        if img:
            attach(event.image, img, f"events/event-1{Path(img).suffix}")
        event.save()

    def seed_mantras(self):
        Mantra.objects.all().delete()
        english = (
            "ōṁ namō varāhavadanāyai namaḥ |\n"
            "ōṁ namō vārāhyai namaḥ |\n"
            "ōṁ vararūpiṇyai namaḥ |\n"
            "ōṁ krōḍānanāyai namaḥ |\n"
            "ōṁ kōlamukhyai namaḥ |\n"
            "ōṁ jagadambāyai namaḥ |\n"
            "ōṁ taruṇyai namaḥ |\n"
            "ōṁ viśveśvaryai namaḥ |\n"
            "ōṁ śankhinyai namaḥ | 9 |ōṁ cakrinyai namaḥ |\n"
            "ōṁ khaḍgaśūlagadāhastāyai namaḥ |\n"
            "ōṁ musaladhāriṇyai namaḥ |\n"
            "ōṁ halasakādi samāyuktāyai namaḥ |\n"
            "ōṁ bhaktānāmabhayapradāyai namaḥ |\n"
            "ōṁ iṣṭārthadāyinyai namaḥ |\n"
            "ōṁ ghōrāyai namaḥ |\n"
            "ōṁ mahāghōrāyai namaḥ |"
        )
        tamil = (
            "ஸ்ரீ வராஹி அஷ்டோத்திரம்\n\n"
            "ஓம் வராஹவதனாயை நம:\n"
            "ஓம் வராஹ்யை நம:\n"
            "ஓம் வரரூபிண்யை நம:\n"
            "ஓம் க்ரோடானனாயை நம:\n"
            "ஓம் கோலமுக்யை நம:\n"
            "ஓம் ஜகதம்பாயை நம:"
        )
        hindi = (
            "ॐ अष्टम ग्लौं नमो वराहवदनायै नमः।\n"
            "ॐ अष्टम ग्लौं नमो वाराह्यै नमः।\n"
            "ॐ अष्टम ग्लौं वररूपिण्यै नमः।\n"
            "ॐ अष्टम ग्लौं क्रोडाननायै नमः।\n"
            "ॐ अष्टम ग्लौं कोलमुख्यै नमः।\n"
            "ॐ अष्टम ग्लौं जगदम्बायै नमः।"
        )
        mantras = [
            {
                "name": "Varahi Ashtothram Mantra",
                "short": "The Varahi Moola Mantra is a powerful hymn that contains the essence of all the mantras related to the goddess.",
                "about_title": "About Goddess Varahi",
                "about": "The Varahi Moola Mantra is a powerful hymn that contains the essence of all the mantras related to the goddess. Varahi Devi is the Shakti (feminine energy) and the consort of Varaha, the boar avatar of Lord Vishnu. She is associated with strength, courage, and protection, and is often worshipped for her ability to overcome obstacles and enemies.",
                "image": find_asset("radiant lotus goddess") or find_asset("golden lakshmi"),
                "en": english,
                "ta": tamil,
                "hi": hindi,
            },
            {
                "name": "Hanuman Ashtothram Mantra",
                "short": "The Hanuman Ashtottara Shatanamavali, or Hanuman Ashtothram, is a sacred mantra consisting of 108 names dedicated to Lord Hanuman.",
                "about_title": "About Lord Hanuman",
                "about": "Chanting the 108 names of Hanuman bestows courage, devotion, protection and the strength to overcome life's challenges.",
                "image": find_asset("generated image 3 (14)") or find_asset("golden ganesha"),
                "en": "ōṁ ānjaneyāya namaḥ |\nōṁ mahāvīrāya namaḥ |\nōṁ hanumate namaḥ |",
                "ta": "ஓம் ஆஞ்சநேயாய நம:\nஓம் மஹாவீராய நம:",
                "hi": "ॐ आञ्जनेयाय नमः।\nॐ महावीराय नमः।",
            },
            {
                "name": "Shiva Ashtothram Mantra",
                "short": "Chanting the Shiva Ashtothram is a form of devotional practice that helps individuals establish a deeper connection with Lord Shiva.",
                "about_title": "About Lord Shiva",
                "about": "The Shiva Ashtothram praises the auspicious names of Mahadeva, bringing inner peace, protection and spiritual clarity.",
                "image": find_asset("generated image 3 (15)") or find_asset("golden temple fire"),
                "en": "ōṁ śivāya namaḥ |\nōṁ maheśvarāya namaḥ |\nōṁ śambhave namaḥ |",
                "ta": "ஓம் சிவாய நம:\nஓம் மஹேஸ்வராய நம:",
                "hi": "ॐ शिवाय नमः।\nॐ महेश्वराय नमः।",
            },
            {
                "name": "Subramanya Ashtothram Mantra",
                "short": "Lord Subramanya is the son of supreme deities Shiva and Parvati and is the younger brother of Lord Ganesha.",
                "about_title": "About Lord Subramanya",
                "about": "Worship of Lord Subramanya grants wisdom, valour and victory over inner and outer conflicts.",
                "image": find_asset("generated image 3 (16)") or find_asset("radiant durga"),
                "en": "ōṁ ṣaṇmukhāya namaḥ |\nōṁ skandāya namaḥ |\nōṁ subrahmaṇyāya namaḥ |",
                "ta": "ஓம் ஷண்முகாய நம:\nஓம் ஸ்கந்தாய நம:",
                "hi": "ॐ षण्मुखाय नमः।\nॐ स्कन्दाय नमः।",
            },
            {
                "name": "Ganesha Ashtothram Mantra",
                "short": "Lord Ganesha is known as the remover of obstacles. Chanting his names is believed to help overcome challenges and obstacles.",
                "about_title": "About Lord Ganesha",
                "about": "The Ganesha Ashtothram invokes Vighnaharta for auspicious beginnings, wisdom and the removal of obstacles.",
                "image": find_asset("golden ganesha") or find_asset("ganesha temple elegance"),
                "en": "ōṁ gaṇeśāya namaḥ |\nōṁ vignahartrē namaḥ |\nōṁ lambodarāya namaḥ |",
                "ta": "ஓம் கணேசாய நம:\nஓம் விக்னஹர்த்ரே நம:",
                "hi": "ॐ गणेशाय नमः।\nॐ विघ्नहर्त्रे नमः।",
            },
        ]
        for i, m in enumerate(mantras, start=1):
            obj = Mantra(
                name=m["name"],
                short_description=m["short"],
                about_title=m["about_title"],
                about_text=m["about"],
                text_english=m["en"],
                text_tamil=m["ta"],
                text_hindi=m["hi"],
                order=i,
            )
            if m["image"]:
                attach(obj.image, m["image"], f"mantras/{i}{Path(m['image']).suffix}")
            obj.save()

    def seed_gallery(self):
        GalleryImage.objects.all().delete()
        files = [
            find_asset("shas1"),
            find_asset("shas2"),
            find_asset("shas3"),
            find_asset("shas10"),
            find_asset("shas-300"),
            find_asset("hindu homa"),
            find_asset("vedic homam"),
        ]
        for i, src in enumerate([f for f in files if f], start=1):
            img = GalleryImage(title=f"Sacred moment {i}", is_featured=i == 1, order=i)
            attach(img.image, src, f"gallery/{i}{src.suffix}")
            img.save()

        GalleryVideo.objects.all().delete()
        thumb = find_asset("hindu homa") or find_asset("golden temple fire")
        for i in range(1, 4):
            vid = GalleryVideo(title="Vedic Agni Homam Ceremony", duration="2:45", show_on_home=True, order=i)
            if thumb:
                attach(vid.thumbnail, thumb, f"videos/{i}{thumb.suffix}")
            vid.save()

    def seed_about(self):
        VedicPrinciple.objects.all().delete()
        items = [
            ("Vedic Tradition", find_asset("ab1")),
            ("Sacred Scriptures", find_asset("vedic scriptures") or find_asset("ab2")),
            ("Traditional Rituals", find_asset("ab2") or find_asset("ornate brass deepam with flower petals")),
            ("Devotional Commitment", find_asset("ab3") or find_asset("ab4")),
        ]
        for i, (title, src) in enumerate(items, start=1):
            obj = VedicPrinciple(title=title, order=i)
            if src:
                attach(obj.image, src, f"about/principle-{i}{Path(src).suffix}")
            obj.save()
        AboutHighlight.objects.all().delete()
        for i, title in enumerate(
            ["Worldwide Online Services", "Dedicated Support", "Authentic Vedic Rituals", "Spiritual Well-being"],
            start=1,
        ):
            AboutHighlight.objects.create(title=title, order=i)

    def seed_locations(self):
        Location.objects.all().delete()
        img = find_asset("k1") or find_asset("golden temple")
        loc = Location(
            name="Homam & Pooja Services — Madambakkam",
            city="Chennai",
            state="Tamil Nadu",
            address="Shivalaya No 82 A Dhenupuri Housing Colony, Anjaneyar Kovil Street, Madambakkam, Chennai 600126",
            phone="+91 8825758721",
            is_primary=True,
            order=1,
        )
        if img:
            attach(loc.image, img, f"locations/chennai{Path(img).suffix}")
        loc.save()
        Location.objects.create(
            name="Online Pooja Desk",
            city="Worldwide",
            state="India",
            address="Live Sankalpam and video rituals arranged from Chennai for devotees across the globe.",
            phone="+91 98415 58766",
            order=2,
        )

    def seed_ceremonies(self):
        CeremonyGroup.objects.all().delete()
        groups = [
            (
                "Birth & Child Ceremonies",
                "Welcoming a new life is a sacred moment. Through our Online Pooja services, families can easily arrange traditional rituals to bless the child with health, intelligence, and prosperity.",
                find_asset("generated image 6 (2)") or find_asset("devotee praying"),
                "left",
                [
                    ("Garbha Samrakshana Homam", "During pregnancy & Safe childbirth"),
                    ("Namakarana", "Naming ceremony"),
                    ("Annaprasana", "First feeding"),
                    ("Vidyarambham", "Education Special Homam"),
                ],
            ),
            (
                "Marriage Ceremonies",
                "Marriage is one of the most important samskaras in Hindu tradition. With our Pooja service Online, you can ensure every ritual is performed flawlessly by experienced priests.",
                find_asset("crimson gold mandala") or find_asset("generated image 6 (1)"),
                "right",
                [
                    ("Hindu Wedding (Vivaha Homam)", ""),
                    ("Grihapravesam for newly married couples", ""),
                    ("Relationship Stability (Uma Maheshwara Homam)", ""),
                    ("Love and Marriage (Swayamvara Parvathi Homam)", ""),
                ],
            ),
            (
                "House & Property Ceremonies",
                "Ensure positivity and divine energy in your home or workspace through powerful Vedic rituals. Our Online Pooja services help you organise these ceremonies with ease and authenticity.",
                find_asset("generated image 5 (5)") or find_asset("k1"),
                "left",
                [
                    ("Bhoomi Pooja (Land worship, Vastu Shanti, Japam)", ""),
                    ("Vastu Shanti (Vastu Homam)", ""),
                    ("Hotel Opening Pooja (Annapurna Homam)", ""),
                    ("Jewellery shop opening Pooja (Lakshmi Kubera Homam)", ""),
                ],
            ),
            (
                "Spiritual & Ancestral Ceremonies",
                "Seek blessings, remove doshas, and maintain spiritual harmony through sacred rituals. With Pooja service Online, devotees can connect with priests and perform these rituals without hassle.",
                find_asset("vibrant hindu puja") or find_asset("hindu homa"),
                "right",
                [
                    ("Pitru Tarpanam & Shraddha", ""),
                    ("Amavasya & Pournami Poojas (Ayyappan Deiv Homam)", ""),
                    ("Navagraha Shanti Homam (Navagraha Homam)", ""),
                    ("Rahu-Ketu / Kalasarpa Shanti", ""),
                ],
            ),
        ]
        for i, (title, desc, img, pos, items) in enumerate(groups, start=1):
            group = CeremonyGroup(title=title, description=desc, image_position=pos, order=i)
            if img:
                attach(group.image, img, f"ceremonies/{i}{Path(img).suffix}")
            group.save()
            for n, (t, sub) in enumerate(items, start=1):
                CeremonyItem.objects.create(group=group, title=t, subtitle=sub, order=n)

    def seed_kumbha(self):
        KumbhaType.objects.all().delete()
        types = [
            ("Ashtabandhana Kumbhabhishekam", "This type of temple Kumbhabhishekam is performed periodically to renew the spiritual energy of the temple. It is usually conducted once every 12 years.", find_asset("k1")),
            ("Anavarthana Kumbhabhishekam", "Anavarthana Kumbhabhishekam Ceremony is performed when a new temple is constructed and the deity is installed for the first time.", find_asset("k2")),
            ("Punaravarthana Kumbhabhishekam", "This Temple Re-Consecration ritual is performed when a temple undergoes renovation or restoration.", find_asset("k3")),
            ("Antharishta Kumbhabhishekam", "Antharishta (Jeel) Temple Kumbhabhishekam is performed when temple worship has been interrupted for a long period.", find_asset("k4")),
        ]
        for i, (title, desc, img) in enumerate(types, start=1):
            obj = KumbhaType(title=title, description=desc, order=i)
            if img:
                attach(obj.image, img, f"kumbha/{i}{Path(img).suffix}")
            obj.save()

        KumbhaProcessStep.objects.all().delete()
        steps = [
            ("Temple Purification (Udaka Shanthi)", find_asset("k1")),
            ("Ganapathi Homam", find_asset("k2")),
            ("Yagasala Preparation", find_asset("k3")),
            ("Kumbha Sthapanam", find_asset("k4")),
            ("Homams and Vedic Chanting", find_asset("k5")),
            ("Final Kumbhabhishekam Ceremony", find_asset("k6")),
            ("Maha Deepaaradhana", find_asset("k7")),
        ]
        for i, (title, img) in enumerate(steps, start=1):
            obj = KumbhaProcessStep(title=title, order=i)
            if img:
                attach(obj.image, img, f"kumbha/process/{i}{Path(img).suffix}")
            obj.save()

    def seed_admin(self):
        User = get_user_model()
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@shastrigal.com", "admin123")
