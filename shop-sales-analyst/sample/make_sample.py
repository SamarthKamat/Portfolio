"""Creates sample/sample_sales.csv: invented sales for an imaginary general store."""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

# name, category, price, cost, units a day, stock today
ITEMS = [
    ("Basmati Rice 5kg", "Groceries", 520, 455, 3.2, 14), ("Wheat Flour 5kg", "Groceries", 265, 232, 4.0, 60),
    ("Toor Dal 1kg", "Groceries", 172, 149, 4.5, 85), ("Sugar 1kg", "Groceries", 46, 44.5, 9.0, 40),
    ("Sunflower Oil 1L", "Groceries", 148, 143, 7.5, 160), ("Coconut Oil 500ml", "Groceries", 165, 134, 3.0, 70),
    ("Tea Powder 500g", "Groceries", 255, 208, 2.6, 48), ("Salt 1kg", "Groceries", 28, 22, 4.0, 150),
    ("Milk 500ml", "Dairy", 30, 28, 22.0, 60), ("Butter 100g", "Dairy", 60, 53, 5.0, 22),
    ("Paneer 200g", "Dairy", 95, 78, 3.8, 9), ("Curd 400g", "Dairy", 40, 42, 6.0, 18),
    ("Potato Chips", "Snacks", 20, 16, 14.0, 220), ("Cashew Nuts 250g", "Snacks", 320, 245, 2.4, 36),
    ("Cream Biscuits", "Snacks", 35, 28, 8.0, 130), ("Instant Noodles", "Snacks", 15, 12.5, 12.0, 65),
    ("Dark Chocolate", "Snacks", 110, 84, 2.2, 40), ("Bath Soap", "Personal care", 42, 33, 5.0, 95),
    ("Shampoo 180ml", "Personal care", 145, 112, 1.8, 30), ("Toothpaste 150g", "Personal care", 98, 77, 2.6, 52),
    ("Sunscreen 50ml", "Personal care", 349, 262, 0.8, 34), ("Dish Wash 500ml", "Household", 105, 83, 2.3, 44),
    ("Detergent 1kg", "Household", 135, 109, 3.1, 58), ("Floor Cleaner 1L", "Household", 189, 146, 1.4, 25),
    ("LED Bulb 9W", "Household", 99, 68, 1.0, 40),
]
# Sold early in the period, then stopped. name, category, price, cost, units a day, stock, days until it stops
STUCK = [
    ("Umbrella Large", "Seasonal", 380, 265, 1.6, 42, 60), ("Raincoat Adult", "Seasonal", 650, 455, 0.9, 23, 55),
    ("Mosquito Bat", "Household", 420, 310, 0.6, 17, 95), ("Diet Muesli 1kg", "Groceries", 540, 432, 0.4, 12, 110),
]
START, DAYS = date(2026, 6, 24), 180


def main():
    rng = random.Random(7)
    rows, bill = [], 1000
    for n in range(DAYS):
        day = START + timedelta(days=n)
        boost = [0.88, 0.9, 0.92, 0.95, 1.05, 1.35, 1.2][day.weekday()] * (1 + 0.18 * n / DAYS)
        if date(2026, 10, 28) <= day <= date(2026, 11, 8):
            boost *= 1.45
        lines = []
        for item in ITEMS + [s[:6] for s in STUCK if n < s[6]]:
            left = max(0, round(rng.gauss(item[4] * boost, (item[4] * boost) ** 0.5)))
            while left > 0:
                qty = min(left, rng.choice([1, 1, 2, 3, 4]))
                lines.append((item, qty))
                left -= qty
        rng.shuffle(lines)
        while lines:
            bill += 1
            customer = f"Demo customer {rng.randint(1, 90)}" if rng.random() < 0.55 else "Cash"
            basket = {}
            for _ in range(min(len(lines), rng.choice([1, 2, 2, 3, 4]))):
                item, qty = lines.pop()
                basket[item] = basket.get(item, 0) + qty
            for (name, category, price, cost, _, stock), qty in basket.items():
                rows.append([day.strftime("%d/%m/%Y"), f"B{bill}", customer, name, category, qty, price, cost, stock])
    with (Path(__file__).parent / "sample_sales.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Date", "Bill No", "Customer", "Product", "Category", "Quantity", "Selling Price", "Cost Price", "Stock Left"])
        w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    main()
