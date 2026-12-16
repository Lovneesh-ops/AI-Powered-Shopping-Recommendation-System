from pathlib import Path
from recommendation import ShoppingRecommender
from data_processing import load_products, filter_by_category, format_product
from evaluation import run_demo_evaluation

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "products.csv"


def get_number(prompt, minimum=None, maximum=None):
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if minimum is not None and value < minimum:
                print(f"Enter a value of at least {minimum}.")
                continue
            if maximum is not None and value > maximum:
                print(f"Enter a value no greater than {maximum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def show_products(products):
    print("\nID   PRODUCT                         CATEGORY       PRICE")
    print("-" * 66)
    for p in products:
        print(f"{p['product_id']:<4} {p['name'][:30]:<30} {p['category'][:14]:<14} ${p['price']:>7.2f}")
    print()


def main():
    products = load_products(DATA_FILE)
    if not products:
        print("No products were loaded. Check data/products.csv.")
        return

    engine = ShoppingRecommender(products)
    budget = None
    preferences = {"categories": [], "keywords": []}
    cart = []

    while True:
        print("          AI SHOPPING ASSISTANT")
        print("1. View available products")
        print("2. Get personalised AI recommendations")
        print("3. Set shopping budget")
        print("4. Browse products by category")
        print("5. Add product to shopping cart")
        print("6. View shopping cart and total")
        print("7. Run recommendation evaluation")
        print("8. Exit")

        choice = input("\nChoose an option (1-8): ").strip()

        if choice == "1":
            show_products(products)

        elif choice == "2":
            print("\nEnter preferences separated by commas.")
            cats = input("Preferred categories (e.g. Electronics, Books): ").strip()
            words = input("Interests/keywords (e.g. wireless, fitness, fiction): ").strip()
            preferences["categories"] = [x.strip() for x in cats.split(",") if x.strip()]
            preferences["keywords"] = [x.strip() for x in words.split(",") if x.strip()]
            max_price = budget
            if max_price is None:
                use_budget = input("Set a budget for this search? (y/n): ").strip().lower()
                if use_budget == "y":
                    max_price = get_number("Maximum budget ($): ", minimum=0)
            results = engine.recommend(
                preferences["categories"], preferences["keywords"],
                max_price=max_price, top_n=5
            )
            print("\nRECOMMENDED PRODUCTS")
            if not results:
                print("No matching products found. Try broader preferences or a higher budget.")
            for rank, item in enumerate(results, start=1):
                print(f"\n{rank}. {format_product(item)}")
                print(f"   Recommendation score: {item['score']:.3f}")
                print(f"   Reason: {item['reason']}")

        elif choice == "3":
            entered = input("Enter maximum budget in dollars (or blank to clear): ").strip()
            if not entered:
                budget = None
                print("Budget limit cleared.")
            else:
                try:
                    budget = float(entered)
                    if budget < 0:
                        raise ValueError
                    print(f"Budget set to ${budget:.2f}.")
                except ValueError:
                    print("Please enter a valid non-negative amount.")

        elif choice == "4":
            categories = sorted({p["category"] for p in products})
            print("\nCategories: " + ", ".join(categories))
            selected = input("Enter a category: ").strip()
            matches = filter_by_category(products, selected)
            if matches:
                show_products(matches)
            else:
                print("No products found in that category.")

        elif choice == "5":
            product_id = input("Enter product ID to add: ").strip()
            match = next((p for p in products if p["product_id"] == product_id), None)
            if match:
                cart.append(match)
                print(f"Added {match['name']} to your cart.")
            else:
                print("Unknown product ID.")

        elif choice == "6":
            print("\nYOUR SHOPPING CART")
            if not cart:
                print("Your cart is empty.")
            else:
                total = 0.0
                for item in cart:
                    print(f"- {item['name']}: ${item['price']:.2f}")
                    total += item["price"]
                print("-" * 35)
                print(f"Total: ${total:.2f}")
                if budget is not None:
                    print(f"Budget remaining: ${budget - total:.2f}")
                    if total > budget:
                        print("Warning: cart total exceeds your budget.")

        elif choice == "7":
            metrics = run_demo_evaluation(products)
            print("\nDEMO EVALUATION")
            print("This uses illustrative test preferences and relevance labels.")
            for key, value in metrics.items():
                print(f"{key}: {value:.3f}")

        elif choice == "8":
            print("Thank you for using the AI Shopping Assistant.")
            break
        else:
            print("Invalid option. Choose a number from 1 to 8.")


if __name__ == "__main__":
    main()
