import csv


def load_products(file_path):
    products = []
    required = {"product_id", "name", "category", "description", "price", "tags"}
    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if not required.issubset(set(reader.fieldnames or [])):
            raise ValueError(f"CSV must contain columns: {', '.join(sorted(required))}")
        for row in reader:
            try:
                price = float(row["price"])
                if price < 0:
                    continue
                products.append({
                    "product_id": row["product_id"].strip(),
                    "name": row["name"].strip(),
                    "category": row["category"].strip(),
                    "description": row["description"].strip(),
                    "price": price,
                    "tags": row["tags"].strip()
                })
            except (TypeError, ValueError):
                # Skip rows with invalid prices instead of crashing the application.
                continue
    return products


def filter_by_category(products, category):
    return [p for p in products if p["category"].casefold() == category.casefold()]


def format_product(product):
    return (f"{product['name']} | {product['category']} | "
            f"${product['price']:.2f} | {product['description']}")
