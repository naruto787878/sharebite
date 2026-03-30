# 🍱 ShareBite — Food Donation Platform

> **Share Food. End Hunger. One Meal at a Time.**

ShareBite is a full-stack Django web application that connects **food donors** (restaurants, individuals, caterers) with **NGOs and volunteers** to reduce food waste and feed communities in need.

---

## 🚀 Features

| Feature | Description |
|---|---|
| 🔐 **JWT Auth** | Register/Login with role-based access (Donor / NGO / Admin) |
| 🍱 **Donor Dashboard** | Add, manage, and track food donations |
| 🤝 **NGO Dashboard** | Browse, accept, and complete food collection |
| 🤖 **AI Assistant** | Gemini-powered chat for food safety tips & platform help |
| 📍 **Location** | GPS auto-detect, Leaflet map for nearby donations |
| 🛡️ **Admin Panel** | Full system management + analytics |
| 🔌 **REST API** | Complete DRF API with JWT authentication |

---

## 🛠 Tech Stack

- **Backend:** Django 4.2 + Django REST Framework
- **Auth:** JWT via `djangorestframework-simplejwt`
- **AI:** Google Gemini API (`google-generativeai`)
- **Maps:** Leaflet.js (OpenStreetMap) + browser Geolocation API
- **Frontend:** Bootstrap 5, Bootstrap Icons, vanilla JS
- **Database:** SQLite (dev) → PostgreSQL (prod)
- **Deploy:** Docker + Gunicorn + WhiteNoise

---

## ⚡ Quick Start

### Option 1: Shell Script
```bash
git clone <repo>
cd sharebite
chmod +x setup.sh
./setup.sh
python manage.py runserver
```

### Option 2: Manual
```bash
# 1. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# 4. Run migrations
python manage.py makemigrations
python manage.py migrate

# 5. Create admin user
python manage.py createsuperuser

# 6. Run server
python manage.py runserver
```

Visit: **http://127.0.0.1:8000** 🎉

### Option 3: Docker
```bash
cp .env.example .env
# Add your API keys to .env
docker-compose up --build
```

---

## 🔑 API Keys Setup

### Gemini AI (Required for AI Assistant)
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create an API key
3. Add to `.env`: `GEMINI_API_KEY=your-key-here`

> 💡 **Without a Gemini key**, the AI assistant uses smart keyword-based fallback responses — still functional!

### Google Maps (Optional)
1. Enable Maps JavaScript API at [Google Cloud Console](https://console.cloud.google.com)
2. Add to `.env`: `GOOGLE_MAPS_API_KEY=your-key-here`

> 💡 **Without Google Maps**, the app uses free Leaflet.js with OpenStreetMap.

---

## 📁 Project Structure

```
sharebite/
├── config/                  # Django settings, URLs, WSGI
│   ├── settings.py
│   └── urls.py
├── users/                   # Custom User model, auth views
│   ├── models.py            # User with role field
│   ├── views.py             # Login, register, dashboards
│   └── forms.py
├── donations/               # Food donation management
│   ├── models.py            # Donation model
│   ├── views.py             # CRUD for donations
│   └── forms.py
├── ngo/                     # NGO request management
│   ├── models.py            # DonationRequest model
│   └── views.py             # Accept, pick, complete
├── api/                     # REST API + AI
│   ├── views.py             # DRF API views
│   ├── serializers.py       # DRF serializers
│   ├── urls.py              # API endpoints
│   └── gemini_service.py    # Gemini AI integration
├── templates/               # All HTML templates
│   ├── base.html            # Base layout + chat widget
│   ├── home.html            # Landing page
│   ├── users/               # Auth + dashboards
│   ├── donations/           # Donation pages
│   ├── ngo/                 # NGO pages
│   └── admin_panel/         # Admin dashboard
├── static/                  # CSS + JS
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## 🔌 REST API Endpoints

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| POST | `/api/register/` | Create account | No |
| POST | `/api/login/` | Get JWT tokens | No |
| POST | `/api/token/refresh/` | Refresh token | No |
| GET/PUT | `/api/profile/` | View/update profile | ✅ |
| GET | `/api/donations/` | List available donations | No |
| POST | `/api/donations/` | Add donation | ✅ Donor |
| GET | `/api/donations/<id>/` | Donation detail | No |
| GET | `/api/donations/nearby/?lat=&lng=&radius=` | Nearby donations | No |
| POST | `/api/donations/<id>/accept/` | Accept donation | ✅ NGO |
| GET | `/api/requests/my/` | My NGO requests | ✅ NGO |
| PATCH | `/api/requests/<id>/status/` | Update request status | ✅ NGO |
| POST | `/api/assistant/` | Chat with Gemini AI | No |
| GET | `/api/analytics/` | Platform stats | ✅ Admin |

---

## 👤 User Roles

| Role | Capabilities |
|---|---|
| **Donor** | Add food, edit/cancel own donations, view history |
| **NGO** | Browse donations, accept/pick/complete, view map |
| **Admin** | All of the above + manage users, view analytics |

---

## 🤖 AI Assistant

The floating chat widget uses **Google Gemini Pro** to answer:
- How to donate food
- Food safety guidelines
- Platform navigation help
- NGO collection process
- Food storage tips

**API Endpoint:**
```bash
POST /api/assistant/
Content-Type: application/json

{
  "message": "How do I donate food?",
  "history": []   # optional conversation history
}
```

**Response:**
```json
{
  "message": "How do I donate food?",
  "response": "🍱 Here's how to donate...",
  "timestamp": "2026-01-01T12:00:00Z"
}
```

---

## 🗄️ Database Models

### User
- `username`, `email`, `password`, `role` (donor/ngo/admin)
- `phone`, `address`, `city`, `state`, `pincode`
- `organization_name`, `registration_number` (for NGOs)
- `profile_image`, `bio`, `is_verified`

### Donation
- `donor` (FK → User), `title`, `food_type`, `description`
- `quantity`, `quantity_unit`, `expiry_time`, `pickup_deadline`
- `address`, `city`, `state`, `pincode`, `latitude`, `longitude`
- `image`, `status`, `is_refrigerated`, `allergen_info`

### DonationRequest
- `donation` (FK), `ngo` (FK → User)
- `status`, `message`, `estimated_pickup_time`, `actual_pickup_time`
- `people_served`, `feedback`

---

## 🧪 Demo Accounts

After running `setup.sh` or createsuperuser, create test accounts:

```
Admin:   admin / admin123
Donor:   Create via /register/ (choose Donor)
NGO:     Create via /register/ (choose NGO)
```

---

## 🚢 Deployment

### Render / Railway
```bash
# Set environment variables in dashboard
SECRET_KEY=...
DEBUG=False
GEMINI_API_KEY=...
DATABASE_URL=postgresql://...
ALLOWED_HOSTS=your-domain.com
```

### Docker
```bash
docker-compose up -d
```

---

## 📄 License

MIT License — Free to use, modify, and distribute.

---

**Made with ❤️ to fight hunger | ShareBite 2026**
