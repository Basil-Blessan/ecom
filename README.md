# Rockland Spices — E-Commerce Platform

> **Academic Mini-Project & Production E-Commerce Web Application**  
> *Prepared in accordance with the IEEE 830 Software Requirements Specification (SRS), Third Normal Form (3NF) Relational Database Specification, and the Refined Botanical Artisan Universal UI Design System.*

---

## 🌿 Project Overview

**Rockland Spices** is a specialized direct-to-consumer e-commerce platform designed to streamline the online retail of authentic, premium single-origin spices harvested directly from highland estates in Idukki, Wayanad, and Malabar (Western Ghats, Kerala).

The platform features:
- **Refined Botanical Artisan UI/UX**: Warm linen and raw parchment tones (`#FDFBF7`, `#F7F4EC`), cardamom forest green (`#032119`, `#1A362D`), sun-dried terracotta (`#A14009`, `#C05621`), amber gold (`#D97706`), paired with Playfair Display serifs, Plus Jakarta Sans, and JetBrains Mono typography.
- **Strict 3NF Database Architecture**: 11 normalized tables with parent-child container entities (`carts`/`cart_items`, `wishlists`/`wishlist_items`, `user_addresses`).
- **Dynamic Weight Variant Switching**: Real-time grammage selection (`250g`, `500g`, `1kg`) with instant price recalculation.
- **3-Mode Checkout & Settlement**: Full checkout flow supporting UPI QR escrow simulation, Credit/Debit card validation, and Cash on Delivery (COD).
- **4-Stage Visual Fulfillment Tracking**: Real-time progress bar (`Pending` → `Packed` → `Shipped` → `Delivered`).
- **Estate Operations Admin Console**: Executive KPI dashboard cards (revenue, active orders, stock thresholds), order fulfillment queue, warehouse inventory batch alerts, and customer inquiry logs.

---

## 🗄️ Relational Database Architecture (11 Normalized Tables in 3NF)

| # | Table Name | Purpose / Mapping | Key Attributes |
|---|------------|-------------------|----------------|
| 1 | `users` | Role-based user authentication (Customer & Admin) | `id`, `full_name`, `email`, `password`, `phone_number`, `role`, `created_at` |
| 2 | `user_addresses` | 1:N address book for customers | `id`, `user_id`, `address`, `pincode`, `is_default` |
| 3 | `spice_categories` | Spice classifications & geographic origins | `id`, `category_name`, `origin_region`, `description` |
| 4 | `spice_products` | Product inventory catalog & batch telemetry | `id`, `category_id`, `name`, `botanical_name`, `package_weight`, `price`, `stock_quantity`, `batch_lot`, `harvest_grade`, `piperine_percent`, `altitude`, `curing_time` |
| 5 | `carts` | 1:1 active user shopping cart container | `id`, `user_id`, `created_at`, `updated_at` |
| 6 | `cart_items` | Line items inside user carts | `id`, `cart_id`, `product_id`, `selected_weight`, `quantity`, `added_at` |
| 7 | `wishlists` | 1:1 active user wishlist container | `id`, `user_id`, `created_at` |
| 8 | `wishlist_items` | Line items bookmarked by customers | `id`, `wishlist_id`, `product_id`, `created_at` |
| 9 | `spice_orders` | Historical transactions with locked snapshot address | `id`, `user_id`, `delivery_address`, `total_amount`, `payment_method`, `payment_status`, `order_status`, `order_date` |
| 10 | `order_items` | Line items locking historical unit prices | `id`, `order_id`, `product_id`, `product_name`, `package_weight`, `quantity`, `unit_price` |
| 11 | `product_reviews` | Customer sensory 1-to-5 star aroma ratings | `id`, `user_id`, `product_id`, `rating`, `review_text`, `created_at` |
| * | `customer_inquiries` | Direct inquiries desk (SRS Section 3.12) | `id`, `name`, `email`, `phone`, `subject`, `message`, `is_addressed` |

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- Python 3.10+
- Django 5.x / 6.x

### 2. Navigate to Project
```bash
cd "C:\Users\ASUS TUF GAMING\OneDrive\Desktop\e commerce\rockland_spices"
```

### 3. Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Seed Database with Realistic Botanical Dataset
A custom Django management command has been created to populate the database with users, addresses, categories, products, orders, cart items, reviews, and inquiries:
```bash
python manage.py seed_db
```

### 5. Launch Development Server
```bash
python manage.py runserver 127.0.0.1:8000
```
Visit **http://127.0.0.1:8000/** in your browser.

---

## 🔑 Demo Login Credentials

### 1. Estate Operations Administrator
- **Email:** `admin@rocklandspices.com`
- **Password:** `admin123`
- **Privileges:** Access to `/estate-admin/` (Operations Console, fulfillment queue, inventory safety thresholds, SKU registration, and inquiry desk) as well as the standard Django admin at `/django-admin/`.

### 2. Verified Customer Account
- **Email:** `customer@rocklandspices.com`
- **Password:** `customer123`
- **Customer:** Basil Blessan
- **Privileges:** Active shopping cart, saved addresses, wishlist, order history, and review posting privileges.

---

## 🎨 UI Design System Implementation

The frontend strictly implements the **Refined Botanical Artisan** design system defined in `malabar_reserve/DESIGN.md` and Stitch Universal UI files:
- **Palette**:
  - Primary (`#032119`, `#1A362D`): Cardamom Deep Forest
  - Secondary (`#A14009`, `#C05621`): Sun-Dried Terracotta & Cinnamon
  - Accent / Amber (`#D97706`): Turmeric Gold / AGMARK Certification
  - Canvas (`#FDFBF7`): Raw Parchment
  - Surface Raised (`#F7F4EC`): Linen Cream
  - Borders (`#E5DFD5`): Soft Milled Stone
- **Typography**:
  - Editorial Headlines: `Playfair Display`
  - Functional Elements & Data Grids: `Plus Jakarta Sans`
  - Lot Identifiers & Quantities: `JetBrains Mono`
- **Micro-Interactions**:
  - Dynamic weight pill selector with live price recalculation
  - Keyboard shortcut `Ctrl+K` / `Cmd+K` for global search
  - Auto-dismissing botanical status toasts

---

## 📂 Project Directory Structure

```
rockland_spices/
├── manage.py
├── README.md
├── db.sqlite3
│
├── rockland_spices/
│   ├── settings.py           # Configuration, auth model, templates & static dirs
│   ├── urls.py               # Root URL configuration
│   ├── wsgi.py
│   └── asgi.py
│
├── store/
│   ├── models.py             # 11 normalized 3NF models
│   ├── views.py              # Storefront + Estate Admin views
│   ├── forms.py              # Registration, address, product, and review forms
│   ├── admin.py              # Django admin registrations with inlines
│   ├── context_processors.py # Dynamic cart & wishlist badges
│   ├── urls.py               # Clean modular routes
│   └── management/
│       └── commands/
│           └── seed_db.py    # Database seeder command
│
├── templates/
│   ├── base.html             # Layout with header, terroir ribbon, footer
│   ├── store/
│   │   ├── home.html         # Hero, terroir ribbon, featured lots, inquiry desk
│   │   ├── catalog.html      # Search, filter pills, weight switcher, cards
│   │   ├── product_detail.html # Sourcing telemetry, reviews, weight pills
│   │   ├── cart.html         # Harvest basket manifest & line item adjustment
│   │   ├── checkout.html     # Address selector & UPI/Card/COD settlement
│   │   ├── order_confirmation.html # Order confirmed & receipt manifest
│   │   ├── order_tracking.html # 4-stage visual progress timeline
│   │   ├── wishlist.html     # Saved spice bookmarks
│   │   ├── account.html      # Customer profile & address book manager
│   │   ├── login.html        # Clean authentication form
│   │   └── register.html     # Customer registration form
│   └── admin/
│       ├── dashboard.html    # KPI cards, active orders, stock threshold table
│       ├── orders.html       # Full fulfillment queue with status transitions
│       ├── products.html     # Warehouse inventory ledger & quick stock
│       ├── product_form.html # Add/edit harvest lot form
│       ├── product_confirm_delete.html # Confirmation modal (SRS Section 5.2)
│       └── inquiries.html    # Direct customer communication logs
│
└── static/
    ├── css/
    │   └── custom.css        # Design tokens, scrollbars, micro-animations
    └── js/
        └── main.js           # Search shortcuts, mobile menu, toast dismiss
```
