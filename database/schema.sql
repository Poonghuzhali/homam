-- Homam & Pooja (Shastrigal) — MySQL schema
-- Django also creates this via `python manage.py migrate`.
-- Database: homam_pooja  |  Charset: utf8mb4

CREATE DATABASE IF NOT EXISTS homam_pooja
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE homam_pooja;

-- Core Django tables (auth_user, django_admin_log, django_session, django_migrations)
-- are created by migrate. Application tables:

-- catalog_category, catalog_service, catalog_service_categories,
-- catalog_servicebenefit, catalog_panditoption
-- content_sitesetting, content_heroslide, content_approachcard, content_trustpoint,
-- content_event, content_mantra, content_galleryimage, content_galleryvideo,
-- content_testimonial, content_location, content_ceremonygroup, content_ceremonyitem,
-- content_kumbhatype, content_kumbhaprocessstep, content_vedicprinciple, content_abouthighlight
-- bookings_order, bookings_orderitem
-- inquiries_contactinquiry
