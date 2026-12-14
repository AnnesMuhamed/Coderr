# Coderr – Backend

REST API for **Coderr**, a freelancer platform where business users offer services in three packages (Basic, Standard, Premium) and customers can order them and write reviews.

This repository contains **only the backend**. The frontend was provided by the Developer Akademie and is not part of this repository.

## Tech Stack

- Python 3
- Django
- Django REST Framework
- Token Authentication
- django-filter
- django-cors-headers
- SQLite (development database)

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/AnnesMuhamed/Coderr.git
cd Coderr
```

### 2. Create and activate a virtual environment

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**
```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install the dependencies

```bash
pip install -r requirements.txt
```

### 4. Create the database

The migration files are not part of this repository. Create and apply them with:

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a superuser (optional)

Needed to use the Django admin panel at `http://127.0.0.1:8000/admin/`.

```bash
python manage.py createsuperuser
```

### 6. Start the development server

```bash
python manage.py runserver
```

The API is now available at `http://127.0.0.1:8000/api/`.

## Connecting the Frontend

1. Start the backend server (see above).
2. Open the frontend with **Live Server** on port `5500`.
3. The frontend expects the API at `http://127.0.0.1:8000/api/` (set in `shared/scripts/config.js`).

CORS is configured for `http://127.0.0.1:5500` and `http://localhost:5500`.

## Guest Logins

The frontend has guest login buttons for a customer and a business user. Since the database is not part of this repository, the guest users have to be created once:

1. Open the frontend and **register** two users via the registration page:
   - one user with the type **Customer**
   - one user with the type **Business**
2. Enter their usernames and passwords in the frontend file `shared/scripts/config.js`:

```javascript
const GUEST_LOGINS = {
    customer : {
        username: 'your_customer_username',
        password: 'your_customer_password'
    },
    business : {
        username: 'your_business_username',
        password: 'your_business_password'
    }
}
```

## Running the Tests

```bash
python manage.py test
```

### Test Coverage

```bash
coverage run --omit="*/.venv/*,*/migrations/*" manage.py test
coverage report
```

Current coverage: **99 %**

## API Endpoints

All endpoints start with `/api/`.

### Authentication & Profiles

| Method | Endpoint | Description |
|---|---|---|
| POST | `registration/` | Register a new user (customer or business) |
| POST | `login/` | Log in and receive a token |
| GET / PATCH | `profile/<id>/` | Get or update a user profile |
| GET | `profiles/business/` | List all business profiles |
| GET | `profiles/customer/` | List all customer profiles |

### Offers

| Method | Endpoint | Description |
|---|---|---|
| GET / POST | `offers/` | List offers (with filters, search, ordering and pagination) or create an offer |
| GET / PATCH / DELETE | `offers/<id>/` | Get, update or delete an offer |
| GET | `offerdetails/<id>/` | Get a single offer package |

**Query parameters for `offers/`:** `creator_id`, `min_price`, `max_delivery_time`, `search`, `ordering`, `page`, `page_size`

### Orders

| Method | Endpoint | Description |
|---|---|---|
| GET / POST | `orders/` | List own orders or create an order |
| PATCH / DELETE | `orders/<id>/` | Update the order status or delete an order (admin only) |
| GET | `order-count/<business_user_id>/` | Number of orders in progress |
| GET | `completed-order-count/<business_user_id>/` | Number of completed orders |

### Reviews

| Method | Endpoint | Description |
|---|---|---|
| GET / POST | `reviews/` | List reviews or create a review |
| PATCH / DELETE | `reviews/<id>/` | Update or delete own review |

**Query parameters for `reviews/`:** `business_user_id`, `reviewer_id`, `ordering`

### General

| Method | Endpoint | Description |
|---|---|---|
| GET | `base-info/` | Platform statistics (no login required) |

## Permissions

| Action | Allowed for |
|---|---|
| Create offers | Business users |
| Update / delete offers | Owner of the offer |
| Create orders | Customer users |
| Update order status | Business user of the order |
| Delete orders | Admins (staff) |
| Create reviews | Customer users (one review per business user) |
| Update / delete reviews | Author of the review |

## Project Structure

```
coder-backend/
├── core/             # Project settings and main URL configuration
├── auth_app/         # Registration, login and user profiles
├── offers_app/       # Offers and offer packages
├── orders_app/       # Orders
├── reviews_app/      # Reviews
├── base_info_app/    # Platform statistics
├── manage.py
└── requirements.txt
```

Each app contains an `api/` folder with `serializers.py`, `views.py`, `urls.py` and, where needed, `permissions.py`.

## Author

**Annes Muhamed**
Portfolio project created during the backend course at the Developer Akademie.
