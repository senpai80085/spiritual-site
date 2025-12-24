# Spiritual Store

A production-ready e-commerce platform built with Django, featuring automatic image optimization, session-based cart management, payment integration, and a clean spiritual-themed design.

## Features

- 🛒 **E-commerce Core**: Product catalog, cart, checkout, order management
- 🔐 **User Authentication**: Registration, login, user profiles
- 💳 **Payment Integration**: Razorpay integration with fallback to dummy provider
- 🖼️ **Auto Image Optimization**: Uploaded images are automatically resized and compressed
- 📊 **Admin Dashboard**: Full CRUD operations for products, orders, and content
- 🔍 **Health Monitoring**: `/health/` endpoint for service status checks
- 📈 **Production-Ready**: Rotating logs, CSP headers, environment-based configuration

## Technology Stack

- **Backend**: Django 4.2+, PostgreSQL 15
- **Frontend**: HTML/CSS (Vanilla), JavaScript
- **Deployment**: Docker, Gunicorn, WhiteNoise
- **Storage**: PostgreSQL, Session-based cart
- **Payments**: Razorpay API

## Quick Start (Docker)

### Prerequisites
- Docker Desktop or Docker Engine
- Git

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd spiritual_store
   ```

2. **Run the setup script** (Windows)
   ```cmd
   .\setup.bat
   ```
   
   This automated script will:
   - Check Docker status
   - Build and start containers
   - Run database migrations
   - Create admin user (`admin` / `admin`)
   - Optionally seed sample data

3. **Access the application**
   - **Storefront**: http://localhost:8000
   - **Admin Dashboard**: http://localhost:8000/admin
   - **Health Check**: http://localhost:8000/health/

## Manual Setup

If you prefer manual control:

```bash
# Build containers
docker-compose build

# Start services
docker-compose up -d

# Wait for database
sleep 10

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Seed content (optional)
docker-compose exec web python manage.py seed_content
```

## Configuration

### Environment Variables

Create a `.env` file or configure in `docker-compose.yml`:

```bash
# Required for Production
SECRET_KEY=your-secret-key-minimum-50-characters
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_NAME=spiritual_store
DB_USER=postgres
DB_PASSWORD=your-secure-password
DB_HOST=db
DB_PORT=5432

# Payments
RAZORPAY_KEY_ID=rzp_live_your_key
RAZORPAY_KEY_SECRET=your_secret

# CORS (comma-separated)
CORS_ALLOWED_ORIGINS=https://yourdomain.com
```

See `.env.example` for complete reference.

### Settings Modules

The project uses environment-specific settings:

- **`config/settings/base.py`**: Shared configuration
- **`config/settings/dev.py`**: Development (DEBUG=True, console logging)
- **`config/settings/prod.py`**: Production (strict validation,PostgreSQL, CSP)

Control via `DJANGO_SETTINGS_MODULE` environment variable:
```bash
# Development (default for manage.py)
DJANGO_SETTINGS_MODULE=config.settings.dev

# Production (default for docker/gunicorn)
DJANGO_SETTINGS_MODULE=config.settings.prod
```

## Project Structure

```
spiritual_store/
├── apps/                  # Django apps
│   ├── accounts/         # User authentication
│   ├── catalog/          # Products & categories
│   ├── cart/             # Session-based cart
│   ├── orders/           # Order management
│   ├── payments/         # Payment providers
│   ├── quotes/           # Daily quotes feature
│   ├── content/          # CMS pages
│   ├── reviews/          # Product reviews
│   └── notifications/    # User notifications
├── config/               # Project configuration
│   ├── settings/         # Environment-specific settings
│   │   ├── base.py
│   │   ├── dev.py
│   │   └── prod.py
│   ├── urls.py
│   └── wsgi.py
├── core/                 # Core utilities
│   ├── feature_flags.py  # Feature toggles
│   ├── events.py         # Event system
│   ├── health.py         # Health check endpoint
│   └── error_handlers.py # Custom error pages
├── templates/            # HTML templates
├── static/               # Static assets
├── logs/                 # Application logs (rotating)
├── docker-compose.yml    # Docker configuration
└── setup.bat             # Automated setup script
```

## Development

### Running Tests

```bash
# All tests
docker-compose exec web python manage.py test

# Specific app
docker-compose exec web python manage.py test apps.orders

# E2E tests
docker-compose exec web python manage.py test apps.orders.tests.test_e2e
```

### Accessing Logs

```bash
# Follow logs
docker-compose logs -f web

# View rotating logs (inside container)
docker-compose exec web cat logs/django.log
```

### Adding Products

1. Login to admin: http://localhost:8000/admin
2. Navigate to **Catalog** → **Products**
3. Click **Add Product**
4. Upload image (auto-optimized to max 1000px, 80% quality JPEG)
5. Save

## Production Deployment

1. **Update environment variables** in docker-compose.yml or create/use `.env`
2. **Set secure SECRET_KEY** (minimum 50 characters)
3. **Configure ALLOWED_HOSTS** (no wildcards)
4. **Set DEBUG=False**
5. **Configure Razorpay** with live credentials
6. **Set up HTTPS** (recommended) and configure SSL settings
7. **Review CORS_ALLOWED_ORIGINS**

### Health Check

The `/health/` endpoint returns service status:

```json
{
  "status": "healthy",
  "services": {
    "database": "connected",
    "cache": "skipped",
    "payment_gateway": "skipped"
  }
}
```

- **200 OK**: All services healthy
- **503 Service Unavailable**: One or more services down

### Security Features

- ✅ CSP (Content Security Policy) headers
- ✅ XSS protection headers
- ✅ X-Frame-Options: DENY
- ✅ Secure cookies (HTTPS environments)
- ✅ HSTS (HTTPS environments)
- ✅ Environment variable validation
- ✅ PostgreSQL connection pooling (10min timeout)
- ✅ Rotating log files (10MB max, 5 backups)

## Troubleshooting

### Docker Issues

**Container fails to start:**
```bash
# Check logs
docker-compose logs web

# Rebuild
docker-compose down
docker-compose up --build
```

**Database connection errors:**
```bash
# Ensure DB is ready
docker-compose ps

# Restart database
docker-compose restart db
```

### Static Files Not Loading

```bash
# Collect static files manually
docker-compose exec web python manage.py collectstatic --noinput

# Restart web service
docker-compose restart web
```

### Image Upload Issues

- Ensure `media/` directory exists and is writable
- Check logs for PIL/Pillow errors
- Verify Pillow is installed: `pip list | grep Pillow`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests
5. Submit a pull request

## License

[Your License Here]

## Support

For issues and questions:
- Check logs: `docker-compose logs -f web`
- Review health check: http://localhost:8000/health/
- Consult PRODUCTION_GUIDE.md for deployment details
