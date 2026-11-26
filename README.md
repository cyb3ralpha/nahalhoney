# Nahal Honey — Online Store

An online honey shop for **Nahal Honey** (Pakistan), built with **Django**, plain **HTML / CSS / JavaScript**, and a **MySQL / MariaDB** database.

Customers see the whole store on **one page**. They can:

- browse honey varieties and jar sizes, and add them to a cart;
- order with **Cash on Delivery**;
- leave a review.

The owner runs everything from **one admin dashboard** at `/dashboard/`: products, orders, reviews, delivery charges, banner slides, contact details, Google (SEO) text and settings.

---

## Contents

1. [Features](#1-features)
2. [Tech stack](#2-tech-stack)
3. [Project structure](#3-project-structure)
4. [Run it on your computer](#4-run-it-on-your-computer)
5. [The admin dashboard](#5-the-admin-dashboard)
6. [How the store works](#6-how-the-store-works)
7. [Database](#7-database)
8. [Pictures and recommended sizes](#8-pictures-and-recommended-sizes)
9. [Editing things by hand in the code](#9-editing-things-by-hand-in-the-code)
10. [SEO (Google)](#10-seo-google)
11. [Tests](#11-tests)
12. [Settings and environment variables](#12-settings-and-environment-variables)
13. [Putting the site online](#13-putting-the-site-online)
14. [Troubleshooting](#14-troubleshooting)

---

## 1. Features

### Storefront (`/`)

Everything is on one page. The navbar links scroll to each section.

| Section | What it does |
|---|---|
| **Announcement bar** | A black strip at the very top with scrolling text: *Cash on Delivery all over Pakistan* and the phone number(s). It **always stays visible**, even while scrolling. |
| **Navbar** | Yellow bar with the logo, links (Home, Shop, About, Reviews, Return Policy) and the cart button. It **hides when you scroll down**, comes back when you **move the cursor to the top of the screen** or **scroll up**, and is always shown near the top of the page. On phones it becomes a menu button. |
| **Hero banner** | Full-width photo slider with a title, description and *Explore Items* button. Changes slide **every 3 seconds**, with arrows and dots. Slides are managed in the dashboard. |
| **Shop Our Varieties** | Product cards grouped by category, with search, sort (featured, price low → high, price high → low) and category filter buttons. Each card shows the photo (4:5 portrait frame), English and Urdu name, jar sizes, price (with a crossed-out old price when on sale), *Out of stock* label, and **Add** to cart. Clicking the photo opens a **quick view** pop-up. |
| **Trusted by Families** | Black band with a gold glow and three figures: happy customers (or "COD" if not set), rating (the figure from Settings, otherwise the average of published reviews) and "Multiple jar sizes". |
| **Our Roots** | Short brand story plus an **"Our Journey" diary**: a leather-look book that opens into lined diary pages with page-turn effects. The diary stays the same size while opening, closing and turning pages. |
| **Reviews** | A black panel with a gold glow, running edge to edge. Shows **one review at a time**, sliding left **every 2 seconds** in an endless loop. It pauses while the mouse is over the card, and you can swipe on phones or click the dots. Only reviews the admin has **published** appear. **Write a Review** opens a form, and new reviews wait for approval. |
| **Footer** | Logo, short description, round social icons (**Instagram, TikTok, Facebook, WhatsApp**), quick links, contact details (address, phone, email) and the return policy. |
| **Cart** | A side drawer. The cart is saved in the browser (`localStorage`), so it survives a page refresh. Shows subtotal, delivery charge and total. |
| **Checkout** | Name, phone, email (optional), city and address, then **Confirm Order (Cash on Delivery)**. Prices and delivery are re-calculated **on the server**, so they can't be changed in the browser. |
| **WhatsApp button** | Floating button with an animated *"Hey, how can I help you?"* bubble that opens a WhatsApp chat. |
| **Favicon** | Browser-tab icon made from the logo. |

### Admin dashboard (`/dashboard/`)

There is only one admin page. `/admin` redirects to it. See [section 5](#5-the-admin-dashboard) for a tab-by-tab guide.

---

## 2. Tech stack

| Part | Technology |
|---|---|
| Backend | Python 3, **Django 6** |
| Database | **MySQL / MariaDB** (developed on XAMPP MariaDB 10.4) through **PyMySQL** |
| Images | **Pillow** (needed for photo uploads) |
| Frontend | Plain **HTML** (Django templates), **CSS** and **vanilla JavaScript**, with no frameworks or build step |
| Fonts | System fonts only (serif headings; handwriting-style fonts in the diary and reviews), so nothing extra to download |

`requirements.txt`:

```
Django>=6.0,<6.2
PyMySQL>=1.1
Pillow>=10.0
```

---

## 3. Project structure

The project is intentionally small. The whole storefront is one template, and the whole admin is another.

```
NahalHoney/
├── manage.py                  Django command-line entry point
├── requirements.txt           Python packages
├── schema.sql                 One-file database schema (see section 7)
├── README.md                  This file
├── ADMIN_LOGIN.txt            Dashboard username/password (private, git-ignored)
├── .gitignore
├── .vscode/
│   ├── tasks.json             "Run Nahal Honey website" task (Ctrl+Shift+B)
│   └── launch.json            Debug configuration (F5)
├── nahalhoney/                Project configuration
│   ├── __init__.py            MySQL driver setup (PyMySQL + MariaDB 10.4 support)
│   ├── settings.py            Settings (database, static/media, security)
│   ├── urls.py                All URLs
│   └── wsgi.py                For production web servers
├── store/                     The shop app
│   ├── models.py              Database tables
│   ├── views.py               Storefront, order/review API, SEO files, dashboard and its forms
│   ├── tests.py               Automated tests
│   └── migrations/
│       └── 0001_initial.py    Creates all tables
├── templates/
│   ├── index.html             The whole storefront (one page)
│   └── dashboard.html         The whole admin dashboard, including the login screen
├── static/
│   ├── css/style.css          All styles (storefront first, then the dashboard under `.admin`)
│   ├── js/main.js             Storefront behaviour (navbar, sliders, cart, checkout, reviews, diary)
│   └── images/                logo.jpeg, favicon.ico, apple-touch-icon.png
└── media/                     Uploaded photos
    ├── products/              Product photos
    └── slides/                Hero banner photos
```

### URLs

| URL | What it is |
|---|---|
| `/` | The storefront |
| `/dashboard/` | Admin dashboard (login required) |
| `/admin` | Redirects to `/dashboard/` |
| `/api/orders/` | `POST`, used by the checkout form to place an order (JSON) |
| `/api/reviews/` | `POST`, used by the review form to send a review (JSON) |
| `/sitemap.xml` | Sitemap for Google |
| `/robots.txt` | Instructions for search engines |
| `/favicon.ico` | Redirects to the favicon in `static/images/` |
| `/media/...` | Uploaded photos (served by Django only while `DEBUG` is on) |

---

## 4. Run it on your computer

### What you need

- **Python 3.12+** (`python --version`)
- **XAMPP** (for MySQL/MariaDB), or any MySQL 8 / MariaDB 10.4+ server

### Steps (Windows + XAMPP)

1. **Start MySQL.** Open the XAMPP Control Panel and press **Start** next to *MySQL*.

2. **Create the database** (first time only). Use either option:
   - **Option A, using the schema file (quickest):**
     ```
     C:\xampp\mysql\bin\mysql.exe -u root < schema.sql
     ```
     Or in phpMyAdmin (http://localhost/phpmyadmin), open **Import**, choose `schema.sql`, then **Go**.
   - **Option B, using Django migrations:**
     ```
     C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE IF NOT EXISTS nahalhoney CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
     python manage.py migrate
     ```

3. **Install the Python packages:**
   ```
   pip install -r requirements.txt
   ```

4. **Create an admin login** (first time only):
   ```
   python manage.py createsuperuser
   ```

5. **Start the website:**
   ```
   python manage.py runserver 127.0.0.1:8010
   ```
   In VS Code you can also press **Ctrl+Shift+B** (task "Run Nahal Honey website") or **F5** (debugger).

6. Open **http://127.0.0.1:8010** for the store and **http://127.0.0.1:8010/dashboard/** for the admin.

7. In the dashboard, add a **category**, then **products** with their jar sizes and prices, **hero slides**, and your **contact details**.

> After changing CSS or JS, press **Ctrl+F5** in the browser if you don't see the change. The page also adds a version number to the CSS and JS links (`?v=...`) that changes whenever those files change, so normally a plain refresh is enough.

The dashboard login for this copy of the project is kept in **`ADMIN_LOGIN.txt`**, which is not committed to git.

---

## 5. The admin dashboard

Open `/dashboard/` and sign in. The password field has an **eye** button to show or hide the password. The left sidebar has these tabs:

| Tab | What you can do |
|---|---|
| **Overview** | Total revenue, delivered revenue, number of orders (and products listed), pending orders, and a revenue-per-month chart for the last 12 months. |
| **Products** | Add, edit and delete products: name, Urdu name, category, description, photo (with a live size check), photo *alt text* for Google, optional facts (ingredients, floral source, origin, storage), display order and *Active* switch. Each product has one or more **jar sizes** (weight, price, optional old price for a sale, *Out of stock* switch). Categories are managed here too. The product list shows whether each photo has the right size. |
| **Orders** | All orders with customer details, items and totals. Change the status: **Pending → Processing → Delivered**. Delete orders. |
| **Reviews** | Reviews sent from the website arrive here **unpublished**. **Publish** to show one on the site, **Unpublish** to hide it, or **Delete**. |
| **Delivery** | Delivery charge rules per **category + jar weight** (for example *Honey, 1kg → Rs 250*). |
| **Slides** | Hero banner slides: title, description, photo, order, active switch. Recommended size is shown (see section 8). |
| **Contact** | Store name, phone(s), WhatsApp number, email, address, support hours, Facebook, Instagram and TikTok links. |
| **SEO** | The page title and meta description Google shows, with a live preview, plus links to `sitemap.xml` and `robots.txt`. |
| **Settings** | Default delivery charge, free-delivery threshold, the "happy customers" and rating figures shown in the trust band, and **Change password**. |

Every change shows a green confirmation message. Forms show errors next to the field that needs fixing.

---

## 6. How the store works

### Prices and delivery

- Each product has **variants** (jar sizes), each with its own price. An *old price* higher than the price shows the product as on sale.
- **Delivery charge** for an order:
  1. If the subtotal is at or above **Free delivery over** (Settings), delivery is **free**. Setting it to `0` turns free delivery off.
  2. Otherwise, the **highest** matching rate from **Delivery** (category + weight) among the items in the cart is used.
  3. If no rate matches, the **Default delivery charge** (Settings) is used.
- The server ignores prices sent by the browser and recalculates everything from the database. Out-of-stock or hidden products are rejected, and quantity is capped at 50 per item.

### Orders

1. The customer fills in the checkout form.
2. `POST /api/orders/` saves the order and its items in one transaction and returns an **order number**.
3. The order appears in **Dashboard → Orders** as *Pending*.

### Reviews

1. The customer clicks **Write a Review** and enters name, city, a 1–5 star rating and text.
2. `POST /api/reviews/` saves it as **unpublished**. A hidden "honeypot" field quietly drops spam bots.
3. The admin publishes it in **Dashboard → Reviews**. The 12 most recent published reviews are shown in the slider.

---

## 7. Database

### Tables

| Table | Holds |
|---|---|
| `store_sitesettings` | One row: store name, contact details, social links, SEO title/description, delivery settings, trust-band figures |
| `store_category` | Product categories (name, display order) |
| `store_product` | Products (names, category, description, photo, alt text, optional facts, order, active) |
| `store_productvariant` | Jar sizes: weight, price, old price, out of stock, order |
| `store_deliveryrate` | Delivery charge per category + weight |
| `store_order` | Orders: order number, customer details, subtotal, delivery, total, status, date |
| `store_orderitem` | Items in each order (product name, weight and price are copied, so old orders stay correct if products change later) |
| `store_heroslide` | Hero banner slides |
| `store_review` | Customer reviews and whether they are published |
| `auth_*`, `django_*` | Django's own tables (users/login, sessions, content types, applied migrations) |

### `schema.sql`

`schema.sql` creates the **complete database structure in one file**: the `nahalhoney` database and all 18 tables, with keys and relations. It contains **no store data** (no products, orders, reviews or users).

It also marks Django's migrations as applied, so `python manage.py migrate` doesn't try to create the tables again.

- **Use it for:** setting up a fresh, empty database on another computer or server.
- **Import:** `mysql -u root < schema.sql`, or phpMyAdmin → Import.
- **Then:** `python manage.py createsuperuser`.
- **Don't import it into a database that already has these tables.** MySQL will stop with "table already exists", which protects your data.

### MariaDB 10.4 compatibility

Django 6 officially needs MariaDB 10.5+, but XAMPP ships 10.4. `nahalhoney/__init__.py` makes it work:

- uses **PyMySQL** instead of `mysqlclient`, so no C compiler is needed on Windows;
- allows MariaDB 10.4;
- turns off `INSERT … RETURNING` (needs MariaDB 10.5) and the native UUID type (needs 10.7).

On MySQL 8 or MariaDB 10.11+ everything works exactly like standard Django.

### Backups

```
C:\xampp\mysql\bin\mysqldump.exe -u root nahalhoney > backup.sql
```

Also back up the `media/` folder, which holds the uploaded photos.

---

## 8. Pictures and recommended sizes

| Picture | Best size | Shape | Notes |
|---|---|---|---|
| **Product photo** | **1000 × 1250 px** (min 640 × 800) | Portrait **4:5** | JPG or WebP under 300 KB. Keep the whole jar in the middle with a little space around it. Cards show photos in a 4:5 frame. Other shapes are trimmed at the edges. |
| **Hero slide** | **1920 × 1080 px** | Landscape **16:9** | JPG or WebP under 500 KB. The title sits on the left, so keep the jars in the centre or right. |
| **Logo** | `static/images/logo.jpeg` | | Replace the file to change the logo (also update `favicon.ico` / `apple-touch-icon.png`). |

When you choose a photo in the dashboard, it checks the size immediately and warns if it is too small, the wrong shape (it will be cropped) or a very large file. The product and slide lists show a green or red size badge for each photo.

---

## 9. Editing things by hand in the code

| To change… | Edit |
|---|---|
| **Instagram / TikTok / Facebook links** in the footer | `templates/index.html`, footer `f-social` block. Replace `YOUR_USERNAME` in each link (Instagram: `https://www.instagram.com/YOUR_USERNAME/`, TikTok: `https://www.tiktok.com/@YOUR_USERNAME`, Facebook: `https://www.facebook.com/YOUR_USERNAME`). Each one has a comment above it. |
| Texts in the storefront (headings, about text, return policy, diary pages) | `templates/index.html` |
| Diary pages ("Our Journey") | `templates/index.html`, the `<div class="page" data-title="...">` lines inside `book-page`. Add or remove a `page` div to change the number of pages. |
| Colours | `static/css/style.css`, the variables at the top: `--ink` (black `#141414`), `--gold` (honey yellow `#FFD000`), `--bg` (cream `#fdf8ee`) and others |
| Review slider speed | `static/js/main.js`, the `setInterval(..., 2000)` in the *reviews* block (milliseconds) |
| Hero slider speed | `static/js/main.js`, the `setInterval(..., 3000)` in the *hero slider* block |
| Navbar hide/show behaviour | `static/js/main.js`, the *header / nav* block (`updateHeader`) |

---

## 10. SEO (Google)

- The **page title** and **meta description** are editable in **Dashboard → SEO**.
- Every page includes a **canonical URL**, **Open Graph / Twitter** tags (for link previews) and **JSON-LD structured data** (Organization, WebSite and Product with prices and availability).
- Product photos use their **alt text** (Dashboard → Products).
- `sitemap.xml` and `robots.txt` are generated automatically.
- Set the `SITE_URL` environment variable to the real address (for example `https://nahalhoney.com`) on the live site, so these links use the correct domain.
- Following the client's SEO document, the site **avoids unverified claims** (such as "100% pure" or health promises). Product facts are only shown when filled in.

---

## 11. Tests

```
python manage.py test store
```

There are 7 tests:
- **Single page:** the page renders and contains the main sections.
- **SEO:** meta tags, schema, sitemap and robots are present.
- **Order totals:** prices and delivery are calculated on the server.
- **Order validation:** bad orders are rejected.
- **Review moderation:** new reviews stay hidden until published.
- **Login:** the dashboard requires a login.
- **Dashboard:** the tabs and actions work, including the product stock switch and safe redirects.

Django creates and deletes a temporary test database, so your real data isn't touched.

---

## 12. Settings and environment variables

All settings have local defaults, so nothing needs setting on your own computer.

| Variable | Default | What it does |
|---|---|---|
| `DB_NAME` | `nahalhoney` | Database name |
| `DB_USER` | `root` | Database user |
| `DB_PASSWORD` | *(empty)* | Database password |
| `DB_HOST` | `127.0.0.1` | Database server |
| `DB_PORT` | `3306` | Database port |
| `DJANGO_DEBUG` | `1` | `1` = development mode. **Set to `0` on the live site.** |
| `DJANGO_SECRET_KEY` | development key | **Set a long random value on the live site.** |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated domain names the site answers to, for example `nahalhoney.com,www.nahalhoney.com` |
| `SITE_URL` | *(empty)* | Public address used for canonical links, sitemap and schema, for example `https://nahalhoney.com` |

On Windows PowerShell you set one for the current window like this: `$env:DJANGO_DEBUG = "0"`.

---

## 13. Putting the site online

### Checklist for any host

1. Set `DJANGO_DEBUG=0`, a new `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS` and `SITE_URL`.
2. Point `DB_*` at an **online** MySQL/MariaDB database, and create the tables with `schema.sql` or `python manage.py migrate`.
3. Run `python manage.py collectstatic` and serve the `staticfiles/` folder at `/static/`.
4. Serve the `media/` folder at `/media/`. With `DEBUG` off, Django no longer serves uploaded photos itself.
5. Run the site with a production server through `nahalhoney/wsgi.py` (for example Gunicorn on Linux), not `runserver`.
6. Create the admin login on the server: `python manage.py createsuperuser`.
7. Use **HTTPS**.

### Hosts that suit this project

Django with MySQL and uploaded photos fits hosts that give you a normal server and a persistent disk. Options include **PythonAnywhere** (has MySQL built in), **Railway** or **Render** (with a MySQL add-on), or any VPS.

### Vercel

**The site has not been deployed to Vercel.** A Vercel account is connected, and it currently has no projects.

Vercel can run Django, but this project needs two extra things there first:

| Needed | Why | Options |
|---|---|---|
| **An online database** | Vercel can't reach the MySQL on your computer (XAMPP). | Neon Postgres (added from Vercel → Storage; needs the Postgres driver instead of PyMySQL), or an online MySQL (Aiven, TiDB Cloud) set through the `DB_*` variables |
| **Online storage for uploaded photos** | Files uploaded on Vercel aren't kept, so dashboard uploads would disappear. | Vercel Blob or Cloudinary, connected as Django's file storage. Existing photos can be shipped with the site. |

Once these two choices are made, the deploy also needs a Vercel entry point and a `vercel.json`, `collectstatic` at build time, and the environment variables from section 12.

---

## 14. Troubleshooting

| Problem | Fix |
|---|---|
| `Can't connect to MySQL server` | Start MySQL in the XAMPP Control Panel. Check `DB_HOST` / `DB_PORT`. |
| `Unknown database 'nahalhoney'` | Create it (section 4, step 2). |
| `Table ... already exists` when importing `schema.sql` | The database already has the tables. `schema.sql` is only for an empty database. |
| Changes to CSS/JS don't show | Press **Ctrl+F5**. |
| Port 8010 already in use | The site is already running. Open http://127.0.0.1:8010, or stop the other terminal (Ctrl+C) first. |
| Photos don't show on the live site | With `DEBUG=0`, the web server must serve `/media/` (section 13). |
| A review doesn't appear on the site | New reviews must be **published** in Dashboard → Reviews. |
| The review slider doesn't move | It needs at least **two** published reviews. It also pauses while the mouse is over it. |
| Social icons open "page not found" | Replace `YOUR_USERNAME` in the footer links (section 9). |
| Forgot the dashboard password | `python manage.py changepassword admin` |
