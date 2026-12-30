# Homam & Pooja Service (Shastrigal)

Full-stack website for booking Vedic Homam, Pooja, ceremonies and Kumbhabhishekam — built to match the provided design (Playfair Display + Poppins, maroon `#9B0E07`, gold `#FBC158` / `#C99A45`, text `#3B2520`).

## Tech stack

- **Frontend:** HTML, CSS, JavaScript (Django templates)
- **Backend:** Python, Django 4.2 (original `/admin/` included)
- **Database:** MySQL (`homam_pooja`)

## Project structure

```
Homam/
├── Homam/                  # Original website images & logo
├── database/schema.sql     # MySQL database notes
├── requirements.txt
├── .env / .env.example
└── src/                    # Django project
    ├── manage.py
    ├── config/             # Settings, URLs, WSGI
    ├── apps/
    │   ├── catalog/        # Services, categories, prices
    │   ├── content/        # Pages, events, mantras, gallery
    │   ├── bookings/       # Cart, checkout, orders
    │   └── inquiries/      # Contact / consultation forms
    ├── templates/          # Frontend HTML
    ├── static/             # CSS, JS, static images
    └── media/              # Uploaded / seeded images
```

## Pages

Home, Services (filters + pagination), Service detail, Online Pooja, Events, Mantras (English / Tamil / Hindi), Ceremonies, Kumbhabhishekam, About, Gallery, Locations, Contact, Cart, Checkout (Razorpay-style flow), Payment success.

## Setup (Windows)

1. Install Python 3.11+ and MySQL (XAMPP is fine). Start MySQL.
2. Create the database:

```sql
CREATE DATABASE homam_pooja CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

3. Install packages and run migrations from `src/`:

```bash
pip install -r requirements.txt
cd src
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

4. Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

### Django admin

- URL: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
- Create your own staff account with `python manage.py createsuperuser` after migrations.

Manage pages and their sections, navigation, footer, services, prices, events, mantras, gallery, reviews, orders and enquiries in Django admin. Keep the password private; the seed command's example password is for disposable local development data only.

### If MySQL is not running

Set `DB_ENGINE=sqlite` in `.env`. The same project will use `src/db.sqlite3`.

## Booking flow

Add a service to the cart → enter Sankalpam details → create a server-side Razorpay Test order → complete Razorpay Checkout → verify its signature and captured amount on the server → show payment success. Orders and payment transactions appear in Django admin. Set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` to Test Mode credentials in `.env` before trying checkout; live credentials are rejected. Use only Razorpay's official test payment methods. The app never collects card numbers or CVV.

## Deploy on Render

This repository includes `render.yaml`, `build.sh`, `Procfile`, WhiteNoise static serving, and `DATABASE_URL` support (PostgreSQL on Render or external MySQL such as TiDB Cloud / Aiven).

1. Go to [https://dashboard.render.com/](https://dashboard.render.com/) → **New** → **Blueprint**.
2. Connect the GitHub repo `Poonghuzhali/homam` (`main` branch). Render detects `render.yaml`.
3. Fill in the prompted environment variables:
   - `EMAIL_HOST_USER` (e.g. `poonghuzhaliselvan@gmail.com`)
   - `EMAIL_HOST_PASSWORD` (Gmail App Password)
   - `DEFAULT_FROM_EMAIL` (`Homam & Pooja Bookings <poonghuzhaliselvan@gmail.com>`)
   - `BOOKING_NOTIFY_EMAIL` (`poonghuzhaliselvan@gmail.com`)
   - `RAZORPAY_KEY_ID` (`rzp_test_...`)
   - `RAZORPAY_KEY_SECRET`
4. Optional for initial empty database: set `SEED_ON_BUILD=true` for the first deploy (then set back to `false`).
5. After deploy, open **Shell** in Render and create your admin account:
   ```bash
   python src/manage.py createsuperuser
   ```
   *(Note: Render **Free** web services block outbound SMTP ports `25`, `465`, and `587`. Upgrading the web service to a **Paid** Render instance unblocks ports `465` and `587` for Gmail SMTP.)*
