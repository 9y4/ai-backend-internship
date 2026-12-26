# Product filters and supplier stock

I added filters to the furniture catalog from Day 7. The list shows two products per page so I can try pagination with five sample products. Anyone can browse the products. Changes still require login.

## Run locally

Start PostgreSQL and create a database named `furniture_filters` owned by your local user. Run these commands from this folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
python -c 'import secrets; print(secrets.token_urlsafe(50))'
```

Save the generated value as `SECRET_KEY` in your local `.env`. Fill in `DB_USER` and `DB_PASSWORD`. Keep the file private.

```bash
python manage.py migrate
python manage.py seed_products
python manage.py runserver
```

## Try the filters

Open [the product list](http://127.0.0.1:8000/api/products/). The response includes `count`, `next`, `previous` and `results`. I filter the products before splitting the list into pages. Prices include both limits.

| Request | Result with the sample data |
| --- | --- |
| `/api/products/?category=Office` | Chair and Desk appear on the first page. |
| `/api/products/?category=Office&page=2` | Shelf appears on the second page. |
| `/api/products/?min_price=450&max_price=800` | Chair and Table match. |
| `/api/products/?available=false` | Desk has zero stock. |
| `/api/products/?category=Office&min_price=400&available=true` | Only Chair matches. |

A minimum price above the maximum returns `400`.

## Check supplier stock

In a second terminal, run `python3 mock_supplier.py` from this folder. Open `/api/products/{id}/supplier/` with an ID from the list. The mock supplier uses the product name to look up its stock.

For example, the store has no desks, but the supplier has six. Checking the supplier leaves the store stock unchanged.

To try a timeout, stop the mock server and restart it with `python3 mock_supplier.py --delay 3`. The API waits two seconds and returns `504`. An offline supplier or an invalid reply returns `502`. A missing product returns `404`.

## Tests

Run `python manage.py test catalog -v 2` with a PostgreSQL role that can create a test database. The tests mock supplier calls, so the second terminal is optional.

## What I learned

I used a serializer to check the filters before querying the database. I kept the supplier request separate so people can still browse the catalog if the supplier is offline.
