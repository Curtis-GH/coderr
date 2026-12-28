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
