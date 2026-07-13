# 🏡 LandValue – Land Price Detection System
### Student Academic Project | Django + Bootstrap

---

## Overview
LandValue is a web application that predicts land prices based on location, size, type, road access, nearby facilities, and distance from the city centre. It uses a rule-based algorithm backed by a reference dataset to generate instant price estimates.

---

## Tech Stack
| Layer | Technology |
|---|---|
| Frontend | HTML5, CSS3, Bootstrap 5 |
| Client-Side | Vanilla JavaScript |
| Backend | Python 3.x + Django 4.2 |
| Database | SQLite (default) / MySQL |
| Fonts | Cormorant Garamond + DM Sans |

---

## Quick Start
```bash
# 1. Activate virtual environment
python -m venv venv && source venv/bin/activate   # Mac/Linux
# OR: venv\Scripts\activate                        # Windows

# 2. Install dependencies
pip install Django==4.2.7 Pillow==10.1.0

# 3. Set up database
python manage.py migrate

# 4. Load 40 land records + 12 listings
python manage.py seed_data

# 5. Generate placeholder images
python generate_placeholder_images.py

# 6. Create admin account
python manage.py createsuperuser

# 7. Run server
python manage.py runserver
```
Visit **http://localhost:8000**

---

## Features
- **User auth** — register, login, logout with Django's built-in auth
- **Prediction form** — 6-factor input with live client-side estimate
- **Result page** — predicted price, itemised breakdown, area comparison
- **Listings gallery** — filterable/searchable land listing cards
- **Dashboard** — personal prediction history with confidence ratings
- **Admin panel** — manage dataset, listings, and users at `/admin/`

---

## Prediction Algorithm
```
base       = avg price/sq.yd from matching DB records
bonus      = Σ facility bonuses (school/hospital/market/highway)
penalty    = distance_from_city × 150
final_ppsqy = (base + bonus + road_bonus − penalty) × type_multiplier
total_price = final_ppsqy × land_size
```
See `predictor/prediction_engine.py` for full commented source.

---

*Student academic project. Not for commercial use.*
