import json
import math


def load_products(filename: str) -> list[dict]:
    with open(filename, "r") as file:
        products = json.load(file)

    if not isinstance(products, list):
        raise ValueError("Products must be a list.")

    for product in products:
        if not isinstance(product, dict):
            raise ValueError("Invalid product.")

        for key in ["name", "category"]:
            if not isinstance(product.get(key), str) or not product[key].strip():
                raise ValueError(f"Invalid {key}.")

        price = product.get("price")
        if type(price) not in (int, float) or not math.isfinite(price) or price <= 0:
            raise ValueError("Invalid price.")

        if not isinstance(product.get("available"), bool):
            raise ValueError("Invalid availability.")

    return products


def filter_products(
    products: list[dict],
    category: str | None = None,
    min_price: float = 0,
    max_price: float | None = None,
    available: bool | None = None
) -> list[dict]:

    if not math.isfinite(min_price) or min_price < 0:
        raise ValueError("Invalid minimum price.")

    if max_price is not None and (
        not math.isfinite(max_price) or max_price < min_price
    ):
        raise ValueError("Invalid maximum price.")

    return [
        p for p in products
        if (category is None or p["category"].lower() == category.lower())
        and p["price"] >= min_price
        and (max_price is None or p["price"] <= max_price)
        and (available is None or p["available"] == available)
    ]


def save_products(products: list[dict], filename: str) -> None:
    with open(filename, "w") as file:
        json.dump(products, file, indent=2)


if __name__ == "__main__":
    try:
        products = load_products("products.json")

        results = filter_products(
            products,
            category="Office",
            min_price=100,
            max_price=1000,
            available=True
        )

        print(json.dumps(results, indent=2))

    except (ValueError, OSError) as error:
        print("Error:", error)
