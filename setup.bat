@echo off
setlocal
echo ==========================================
echo   Spiritual Store Setup Helper
echo ==========================================

echo [1/6] Checking Docker...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo Docker is not running. Attempting to start Docker Desktop...
    if exist "C:\Program Files\Docker\Docker\Docker Desktop.exe" (
        start "" "C:\Program Files\Docker\Docker\Docker Desktop.exe"
        echo Waiting for Docker to start. This allows 45 seconds...
        timeout /t 45
    ) else (
        echo Docker Desktop not found in default location. Please start it manually.
        pause
        exit /b
    )
    
    :: Check again
    docker info >nul 2>&1
    if %errorlevel% neq 0 (
        echo Docker failed to start or is still initializing. Please wait a moment and try again.
        pause
        exit /b
    )
)

echo [2/6] Building and Starting Containers...
docker-compose up -d --build

echo [3/6] Waiting for Database to be ready...
echo Waiting 10 seconds...
timeout /t 10 /nobreak >nul

echo [4/6] Running Migrations...
docker-compose exec -T web python manage.py migrate

echo [5/6] Creating Superuser (admin/admin)...
:: We try to create a superuser. If it fails (e.g. already exists), we ignore the error.
docker-compose exec -T -e DJANGO_SUPERUSER_PASSWORD=admin -e DJANGO_SUPERUSER_USERNAME=admin -e DJANGO_SUPERUSER_EMAIL=admin@example.com web python manage.py createsuperuser --noinput 2>nul
if %errorlevel% equ 0 (
    echo Superuser 'admin' created.
) else (
    echo Superuser 'admin' likely already exists.
)

echo [6/6] Seeding Content...
choice /M "Do you want to seed initial products and data?"
if %errorlevel% equ 1 (
    echo Seeding content...
    docker-compose exec -T web python manage.py seed_content
)

echo.
echo ==========================================
echo   Setup Complete!
echo   Application running at: http://localhost:8000
echo   Admin Dashboard: http://localhost:8000/admin
echo   Login: admin / admin
echo ==========================================
endlocal
pause
