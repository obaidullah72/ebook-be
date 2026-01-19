# Ebook Platform - Backend

A Django REST Framework-based backend API for an ebook marketplace platform. Provides authentication, user management, and e-commerce functionality for the ebook platform.

## Features

### Authentication & Authorization
- JWT-based authentication (access & refresh tokens)
- User registration and login
- Token refresh and verification
- Custom user model with roles (Admin/Customer)
- Username or email login support
- Profile image upload support

### User Management
- User registration with validation
- User profile retrieval and management
- Admin user listing (admin-only)
- Customer profile with additional information

### API Features
- RESTful API design
- Custom exception handling
- Standardized API responses
- CORS support for frontend integration
- Token blacklisting for logout

## Tech Stack

- **Django 5.1.1** - High-level Python web framework
- **Django REST Framework 3.15.2** - Powerful toolkit for building Web APIs
- **djangorestframework-simplejwt 5.4.0** - JWT authentication for DRF
- **Pillow 11.0.0** - Image processing library
- **django-cors-headers 4.3.1** - CORS middleware for Django
- **SQLite** - Default database (can be switched to PostgreSQL/MySQL)

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## Setup

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create and activate virtual environment:**

On macOS/Linux:
```bash
python3 -m venv env
source env/bin/activate
```

On Windows:
```bash
python -m venv env
env\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run migrations:**
```bash
python manage.py migrate
```

5. **Create superuser (optional):**
```bash
python manage.py createsuperuser
```

6. **Start development server:**
```bash
python manage.py runserver
```

The API will be available at `http://localhost:5000` (or port 8000 by default).

## Project Structure

```
backend/
├── accounts/           # User authentication and management
│   ├── models.py      # CustomUser and CustomerProfile models
│   ├── views.py       # Authentication views (register, login, profile)
│   ├── serializers.py # User serializers
│   ├── urls.py        # Account-related URL routes
│   └── auth_backends.py # Custom authentication backend
├── store/             # Book/product management (to be implemented)
│   ├── models.py
│   ├── views.py
│   └── urls.py
├── orders/            # Order management (to be implemented)
│   ├── models.py
│   ├── views.py
│   └── urls.py
├── downloads/         # Download tracking (to be implemented)
│   ├── models.py
│   ├── views.py
│   └── urls.py
├── utils/             # Shared utilities
│   ├── exceptions.py  # Custom exception handlers
│   └── responses.py   # Standardized API response helpers
├── server/            # Django project settings
│   ├── settings.py    # Django configuration
│   ├── urls.py        # Main URL configuration
│   ├── wsgi.py        # WSGI config
│   └── asgi.py        # ASGI config
├── manage.py          # Django management script
├── requirements.txt   # Python dependencies
└── db.sqlite3         # SQLite database (development)
```

## API Endpoints

### Authentication Endpoints

Base URL: `/api/users/`

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/register/` | Register a new user | No |
| POST | `/login/` | Login and get JWT tokens | No |
| POST | `/refresh/` | Refresh access token | No |
| POST | `/verify/` | Verify token validity | No |
| GET | `/profile/` | Get current user profile | Yes |
| GET | `/` | List users (admin only) | Yes |

### Request/Response Examples

#### Register User
```http
POST /api/users/register/
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepassword123",
  "first_name": "John",
  "last_name": "Doe"
}
```

#### Login
```http
POST /api/users/login/
Content-Type: application/json

{
  "username": "johndoe",  // or "email": "john@example.com"
  "password": "securepassword123"
}
```

Response:
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

#### Get Profile
```http
GET /api/users/profile/
Authorization: Bearer <access_token>
```

## Configuration

### Environment Variables

For production, consider using environment variables for sensitive settings:

```python
SECRET_KEY = os.environ.get('SECRET_KEY')
DEBUG = os.environ.get('DEBUG', 'False') == 'True'
ALLOWED_HOSTS = os.environ.get('ALLOWED_HOSTS', '').split(',')
```

### CORS Settings

CORS is configured in `settings.py` to allow requests from the frontend. Update `CORS_ALLOWED_ORIGINS` for production:

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:5173",  # Frontend dev server
    "https://yourdomain.com",  # Production frontend
]
```

### JWT Settings

JWT tokens are configured with:
- Access token lifetime: 1 hour
- Refresh token lifetime: 7 days
- Token rotation: Enabled
- Token blacklisting: Enabled

## Database

### Development
SQLite is used by default for development. The database file is `db.sqlite3`.

### Production
For production, switch to PostgreSQL or MySQL:

1. Install database adapter:
```bash
pip install psycopg2-binary  # For PostgreSQL
# or
pip install mysqlclient      # For MySQL
```

2. Update `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'ebook_db',
        'USER': 'db_user',
        'PASSWORD': 'db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

3. Run migrations:
```bash
python manage.py migrate
```

## Media Files

User-uploaded files (like profile images) are stored in the `media/` directory. In production:
- Use cloud storage (AWS S3, Google Cloud Storage, etc.)
- Configure `MEDIA_ROOT` and `MEDIA_URL` appropriately
- Set up proper file serving or CDN

## Admin Panel

Access the Django admin panel at `/admin/`:
- Use the superuser credentials created with `createsuperuser`
- Manage users, books, orders, and other models
- Customize admin interface in respective `admin.py` files

## Testing

Run tests:
```bash
python manage.py test
```

Run specific app tests:
```bash
python manage.py test accounts
```

## Development Commands

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Run server on specific port
python manage.py runserver 5000

# Collect static files (production)
python manage.py collectstatic

# Django shell
python manage.py shell
```

## Security Considerations

### Production Checklist

- [ ] Set `DEBUG = False`
- [ ] Set a strong `SECRET_KEY` (use environment variable)
- [ ] Configure `ALLOWED_HOSTS` properly
- [ ] Use HTTPS (SSL/TLS)
- [ ] Use secure database (PostgreSQL/MySQL)
- [ ] Configure CORS for production domains only
- [ ] Set up proper file storage (cloud storage)
- [ ] Use environment variables for sensitive data
- [ ] Set up proper logging
- [ ] Configure rate limiting
- [ ] Use secure password hashing (Django default is secure)
- [ ] Regular security updates

## API Response Format

All API responses follow a standardized format:

### Success Response
```json
{
  "success": true,
  "message": "Operation successful",
  "data": { ... }
}
```

### Error Response
```json
{
  "success": false,
  "error": "Error message",
  "errors": { ... }  // For validation errors
}
```

## Custom User Model

The project uses a custom user model (`CustomUser`) with:
- Required first_name and last_name
- Role field (ADMIN/CUSTOMER)
- Optional date_of_birth and gender
- Profile image support
- Created_at timestamp

## Dependencies

See `requirements.txt` for full list:
- django==5.1.1
- djangorestframework==3.15.2
- djangorestframework-simplejwt==5.4.0
- pillow==11.0.0
- django-cors-headers==4.3.1

## Troubleshooting

### Migration Issues
```bash
# Reset migrations (development only!)
python manage.py migrate accounts zero
python manage.py migrate
```

### Port Already in Use
```bash
# Use different port
python manage.py runserver 5000
```

### Import Errors
- Ensure virtual environment is activated
- Verify all dependencies are installed: `pip install -r requirements.txt`
- Check Python path and Django installation

### CORS Errors
- Verify `CORS_ALLOWED_ORIGINS` includes frontend URL
- Check `CORS_ALLOW_CREDENTIALS` setting
- Ensure `corsheaders` middleware is in `MIDDLEWARE`

## Contributing

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Run migrations if model changes
5. Test API endpoints
6. Submit a pull request

## License

This project is part of the Ebook Platform application.
