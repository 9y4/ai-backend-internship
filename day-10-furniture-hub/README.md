# Furniture Hub

I built this project on the furniture catalog from the earlier tasks. A shopper can search by name, filter products and see which items fit a budget. A signed-in user can manage products and categories.

## Run locally

Start PostgreSQL and create a database called `furniture_hub` for your local user. Run these commands from this folder.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp -n .env.example .env
python -c 'import secrets; print(secrets.token_urlsafe(50))'
```

Set `SECRET_KEY` to the generated key in your private `.env` file. Fill in `DB_USER` and `DB_PASSWORD`. The test runner needs permission to create a separate PostgreSQL database.

```bash
python manage.py migrate
python manage.py seed_products
python manage.py test catalog -v 2
python manage.py createsuperuser
python manage.py runserver
```

Open [the catalog](http://127.0.0.1:8000/api/products/). Use the login link to add or edit products. For supplier stock, run `python3 mock_supplier.py` in a second terminal. Search and recommendations work even if the supplier is offline.

## Try a budget of 500 SAR

Open [office furniture up to 500 SAR](http://127.0.0.1:8000/api/recommendations/?budget=500&category=Office). With the sample data, the response looks like this.

```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {"id": 1, "name": "Chair", "price": "450.00", "stock": 10, "category": 1},
    {"id": 5, "name": "Shelf", "price": "350.00", "stock": 4, "category": 1}
  ]
}
```

The budget applies to one item at a time. The chair and shelf are two choices. Buying both would cost 800 SAR.

I reused the price and stock filters from Day 8. I only include items in stock that cost at most the budget. I sort them by price from highest to lowest so the closest match comes first. If two prices match, I use the product ID to keep the order stable.

## Routes

| Route | Anyone can use | Login required |
| --- | --- | --- |
| `/api/products/` | GET | POST |
| `/api/products/{id}/` | GET | PATCH, DELETE |
| `/api/categories/` | GET | POST |
| `/api/categories/{id}/` | GET | PATCH, DELETE |
| `/api/recommendations/?budget=500` | GET | Read only |
| `/api/products/{id}/supplier/` | GET | Read only |

- Try `/api/products/?search=cha&category=Office&max_price=500&available=true` to find the chair. Search ignores case and matches part of the name.
- Product lists also accept `min_price` and `page`. Products and recommendations show two results per page.
- A missing or invalid budget returns `400`. A positive budget below every price returns an empty list.
- Guest writes return `403`. Move products out of a category before deleting it.
- See [Day 9](../day-09-testing-documentation/) for product requests, error examples and supplier tests.

## How a recommendation works

1. [The route](catalog/api_urls.py) sends the request to [RecommendationAPI](catalog/api_views.py).
2. [The serializer](catalog/serializers.py) checks that the budget is a positive amount.
3. [The service](catalog/services.py) uses the existing product filters to query PostgreSQL.
4. The view returns a page of products as JSON.

To see how the earlier tasks work together, log in and change the chair stock to zero. Log out and repeat the example. Only the shelf should appear.
