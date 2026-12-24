# Furniture Hub

I used Django views to return JSON for two sample products. I learned how a route passes the product number to a view.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')"
python manage.py migrate
python manage.py runserver
```

Open `/`, `/products/` or `/products/1/`. Try `/products/99/` to see what happens when a product is missing.
