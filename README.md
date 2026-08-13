# LSA Booking Backend

A Django REST Framework backend for searching LSAs, creating bookings, and processing payment webhooks.

## Features

- LSA profile management
- Search LSAs by skills
- User authentication for bookings
- Booking creation
- Booking time validation
- Prevents overlapping confirmed bookings
- Checks LSA availability
- Payment webhook handling
- Automatically updates booking status based on payment status
- API versioning
- Automated tests

## Tech Stack

- Python
- Django
- Django REST Framework
- SQLite
- Requests

## Setup

### 1. Clone the repository

    git clone <your-github-repository-url>
    cd habot_backend

### 2. Create a virtual environment

    python -m venv software

### 3. Activate the virtual environment

Windows:

    software\Scripts\activate

### 4. Install dependencies

    pip install -r requirements.txt

### 5. Run migrations

    python manage.py migrate

### 6. Run the development server

    python manage.py runserver

## API Endpoints

### Search LSA

    GET /api/lsa/?skills=python

### Create Booking

    POST /api/booking/

Authentication is required.

### Payment Webhook

    POST /api/payments/webhook/

Example request:

    {
        "booking_id": 1,
        "status": "success",
        "transaction_id": "TXN123",
        "amount": 500
    }

A successful payment changes the booking status to `confirmed`.

A failed payment changes the booking status to `failed`.

## API Versioning

Versioned endpoints are also available:

    GET /api/v1/lsas/search/
    POST /api/v1/bookings/

## Testing

Run:

    python manage.py test

The project currently has 13 automated tests, and all tests pass successfully.

## Project Structure

    habot_backend/
    ├── bookings/
    │   ├── migrations/
    │   ├── admin.py
    │   ├── apps.py
    │   ├── models.py
    │   ├── serializers.py
    │   ├── views.py
    │   ├── urls.py
    │   └── tests.py
    ├── habot_backend/
    │   ├── settings.py
    │   ├── urls.py
    │   ├── asgi.py
    │   └── wsgi.py
    ├── manage.py
    ├── requirements.txt
    ├── .gitignore
    └── README.md

## Booking Flow

    Parent
       ↓
    Search LSA
       ↓
    Select available LSA
       ↓
    Create Booking
       ↓
    Payment Webhook
       ↓
    Success → Booking Confirmed
    Failed  → Booking Failed