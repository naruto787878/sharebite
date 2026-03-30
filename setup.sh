#!/usr/bin/env bash
# ShareBite — Quick Setup Script
set -e

echo "🍱 ShareBite Setup"
echo "==================="

# Check Python
python --version || { echo "❌ Python not found. Install Python 3.10+"; exit 1; }

# Create virtualenv
echo "📦 Creating virtual environment..."
python -m venv venv
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Install dependencies
echo "⬇️  Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

# Copy env file
if [ ! -f .env ]; then
  cp .env.example .env
  echo "📝 Created .env — please fill in your API keys!"
fi

# Run migrations
echo "🗄️  Running migrations..."
python manage.py makemigrations
python manage.py migrate

# Create superuser
echo ""
echo "👤 Create admin user:"
python manage.py createsuperuser --username admin --email admin@sharebite.org || true

# Collect static files
python manage.py collectstatic --noinput -v 0

echo ""
echo "✅ Setup complete!"
echo "🚀 Run: python manage.py runserver"
echo "🌐 Visit: http://127.0.0.1:8000"
echo "🔧 Admin: http://127.0.0.1:8000/admin"
echo "🤖 API:   http://127.0.0.1:8000/api/"
