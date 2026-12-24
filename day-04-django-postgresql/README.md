# Furniture Database

I used Django and PostgreSQL to store furniture products. Each product belongs to one category.

## Setup

Create a local PostgreSQL database and a user who owns it. In this folder, create a private `.env` file with `DB_NAME`, `DB_USER`, `DB_PASSWORD` and `SECRET_KEY`.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_products
python manage.py runserver
```

## Sample data

| Product | Category | Price in SAR |
| --- | --- | ---: |
| Sofa | Living Room | 1500 |
| Chair | Office | 450 |
| Table | Living Room | 800 |

The command checks the product name and category before adding a row. Running it again keeps any price changes.

## Try the filters

- Open `/products/` to see the products in price order.
- Open `/products/?category=Office` to see the chair.
- Open `/products/?max_price=1000` to see the chair and table.

## Tests

Run `python manage.py test catalog` with a local PostgreSQL user that can create a test database.

## What I learned

I learned how to link products to categories with a foreign key. I used `get_or_create` to avoid adding the same sample product twice.
