# Production Deployment Guide - Spiritual Store

This guide details the steps to take the **Spiritual Store** from local development to a production-ready state using Docker.

## 1. Prerequisites
- **Docker & Docker Compose**: Ensure Docker Desktop or Engine is installed.
- **Razorpay Account**: get your `KEY_ID` and `KEY_SECRET` from the [Razorpay Dashboard](https://dashboard.razorpay.com/).
- **PostgreSQL**: handled via Docker, but ensure port `5432` is free or adjusted in `docker-compose.yml`.

## 2. Quick Setup (Windows)

For an easy start, run the included setup script:
```cmd
.\setup.bat
```
This script handles building, migrating, creating an admin user (`admin` / `admin`), and seeding content automatically.

## 3. Environment Configuration

The application requires specific environment variables for security and integrations.
Create a `.env` file or update the `environment` section in `docker-compose.yml`.

**Critical Variables:**
```yaml
SECRET_KEY: <generate-a-secure-random-string>
DEBUG: 0
ALLOWED_HOSTS: <your-domain.com>,localhost,127.0.0.1
RAZORPAY_KEY_ID: <your_actual_key_id>
RAZORPAY_KEY_SECRET: <your_actual_secret>
POSTGRES_DB: spiritual_store
POSTGRES_USER: postgres
POSTGRES_PASSWORD: <secure_db_password>
```

> **Note**: In `docker-compose.yml`, `DEBUG` is currently set to `0` (Production Mode). This ensures Django runs securely.

## 3. Building and Running

We use `docker-compose` to orchestrate Django and PostgreSQL.

1. **Build the containers**:
   ```bash
   docker-compose build
   ```

2. **Start the services**:
   ```bash
   docker-compose up -d
   ```
   *The `-d` flag runs them in detached mode.*

3. **Verify status**:
   ```bash
   docker-compose ps
   ```
   Ensure `web` and `db` are `Up`.

## 4. Post-Deployment Setup (One-Time)

Once the containers are running, perform these initialization steps inside the `web` container.

1. **Apply Database Migrations**:
   ```bash
   docker-compose exec web python manage.py migrate
   ```

2. **Collect Static Files** (CSS/JS for production):
   ```bash
   docker-compose exec web python manage.py collectstatic --noinput
   ```

3. **Seed Initial Content**:
   Populate the database with the "About Us", "Terms", and initial Products (Crystals, Incense).
   ```bash
   docker-compose exec web python manage.py seed_content
   ```

4. **Create Admin User**:
   ```bash
   docker-compose exec web python manage.py createsuperuser
   ```

## 5. Verification

1. **Access the Site**: Open `http://localhost:8000`.
2. **Check Content**: Verify "About Us" link in the footer works.
3. **Test Payment**:
   - Add items to Cart.
   - Proceed to Checkout.
   - Click "Pay".
   - *Note*: Since `DEBUG=0` (Prod), the system will try to contact Razorpay. If your Keys are valid, it will succeed. If invalid, check logs:
     ```bash
     docker-compose logs -f web
     ```

## 6. Project Architecture Refresher

- **Core**: `core/` contains interfaces, event registry, and feature flags.
- **Apps**: All feature logic resides in `apps/` (Orders, Cart, Payments, etc.).
- **Theme**: Templates are located in `templates/` with a "Spiritual" aesthetic.
- **Safe Fail**: If `Razorpay` keys are missing, the app won't crash on boot, but payments will fail gracefully with an error log.

## 7. Troubleshooting

- **Static Files Missing?**: Ensure you ran `collectstatic`.
- **Database Connection Error?**: Ensure the `db` container is healthy (`docker-compose logs db`).
- **Feature Missing?**: Check `core/feature_flags.py`. All features are enabled by default.

---
*Built with ❤️ by Antigravity*
