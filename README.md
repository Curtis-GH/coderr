# Coderr Backend

REST API for Coderr, a marketplace for freelance services, built with Django and Django REST Framework.

## Requirements

- Python 3.12 or newer

## Getting started

```bash
git clone https://github.com/Curtis-GH/coderr.git
cd coderr
python -m venv env
```

Activate the virtual environment:

- Windows (PowerShell): `env\Scripts\Activate.ps1`
- macOS / Linux: `source env/bin/activate`

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API runs on `http://127.0.0.1:8000/`, the admin panel on `http://127.0.0.1:8000/admin/`.

## Configuration

Optional: copy `.env.template` to `.env` and set `SECRET_KEY` and `DEBUG`.
Without a `SECRET_KEY` a random key is generated on every start.

The frontend is not part of this repository. CORS allows it on port 5500.

## Guest users

The guest login of the frontend needs two accounts. Create them with:

```bash
python manage.py create_guest_users
```

For trying out the frontend, this command additionally creates example offers,
an order and reviews:

```bash
python manage.py create_demo_data
```

## Endpoints

| Method | URL | Access |
|---|---|---|
| POST | `/api/registration/` | public |
| POST | `/api/login/` | public |
| GET | `/api/profile/{pk}/` | authenticated |
| PATCH | `/api/profile/{pk}/` | owner only |
| GET | `/api/profiles/business/` | authenticated |
| GET | `/api/profiles/customer/` | authenticated |
| GET | `/api/offers/` | public |
| POST | `/api/offers/` | business users |
| GET | `/api/offers/{id}/` | authenticated |
| PATCH | `/api/offers/{id}/` | owner only |
| DELETE | `/api/offers/{id}/` | owner only |
| GET | `/api/offerdetails/{id}/` | authenticated |
| GET | `/api/orders/` | authenticated, own orders only |
| POST | `/api/orders/` | customers |
| PATCH | `/api/orders/{id}/` | business user of the order |
| GET | `/api/order-count/{business_user_id}/` | authenticated |
| GET | `/api/completed-order-count/{business_user_id}/` | authenticated |
| GET | `/api/reviews/` | authenticated |
| POST | `/api/reviews/` | customers, one per business user |
| PATCH | `/api/reviews/{id}/` | creator only |
| DELETE | `/api/reviews/{id}/` | creator only |
| GET | `/api/base-info/` | public |

All other endpoints require the header `Authorization: Token <token>`.

## Behaviour worth knowing

- Registration does not enforce password strength rules.
- Every user has exactly one profile, either `customer` or `business`. A
  superuser created on the command line has none and can only use the admin
  panel.
- A second review for the same business user is answered with `403`.
- Only the business user of an order can change its status.
- Orders cannot be deleted through the API, only in the admin panel.
- Unknown fields in status and review updates are answered with `400`.
- Uploaded images are stored in `media/` and are served while `DEBUG` is on.

The offer list is paginated (6 per page, `page`, `page_size`) and supports
`creator_id`, `min_price`, `max_delivery_time`, `search` and `ordering`
(`updated_at`, `min_price`, each also descending with `-`).

An order copies the data of the ordered package, so later changes to an offer
do not alter it. Its status is `in_progress`, `completed` or `cancelled`.

The review list supports `business_user_id`, `reviewer_id` and `ordering`
(`updated_at`, `rating`, each also descending with `-`). Ratings go from 1 to 5.

## Tests

```bash
coverage run manage.py test
coverage report
```
