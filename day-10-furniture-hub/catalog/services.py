import requests


def filter_products(products, filters):
    if "search" in filters:
        products = products.filter(name__icontains=filters["search"])
    if "category" in filters:
        products = products.filter(category__name__iexact=filters["category"])
    if "min_price" in filters:
        products = products.filter(price__gte=filters["min_price"])
    if "max_price" in filters:
        products = products.filter(price__lte=filters["max_price"])
    if filters.get("available") is True:
        products = products.filter(stock__gt=0)
    elif filters.get("available") is False:
        products = products.filter(stock=0)
    return products


def recommend_products(products, budget, category=None):
    filters = {"available": True, "max_price": budget}
    if category:
        filters["category"] = category

    # Show the closest prices to the budget first.
    return filter_products(products, filters).order_by("-price", "id")


class SupplierError(Exception):
    pass


class SupplierTimeout(SupplierError):
    pass


def get_supplier_stock(url, name):
    try:
        response = requests.get(url, params={"name": name}, timeout=2)
        if response.status_code == 404:
            return None
        response.raise_for_status()
        data = response.json()
    except requests.Timeout as error:
        raise SupplierTimeout("The supplier took too long to respond.") from error
    except (requests.RequestException, ValueError) as error:
        raise SupplierError("Could not read the supplier response.") from error

    stock = data.get("stock") if isinstance(data, dict) else None
    if type(stock) is not int or stock < 0:
        raise SupplierError("Invalid stock from the supplier.")
    return stock
