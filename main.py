
import json
import os
from datetime import datetime

GROCERY_FILE = "grocery_autopilot.json"

DEFAULT_ITEMS = [
    {"name": "அரிசி (Rice)", "qty": 10.0, "min_qty": 3.0, "unit": "kg", "auto_reorder": True},
    {"name": "பால் (Milk)", "qty": 2.0, "min_qty": 1.0, "unit": "L", "auto_reorder": True},
    {"name": "பருப்பு (Dal)", "qty": 2.0, "min_qty": 0.5, "unit": "kg", "auto_reorder": True},
    {"name": "சமையல் எண்ணெய் (Cooking Oil)", "qty": 1.5, "min_qty": 0.5, "unit": "L", "auto_reorder": True},
]

def load_grocery():
    if os.path.exists(GROCERY_FILE):
        with open(GROCERY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    save_grocery(DEFAULT_ITEMS)
    return DEFAULT_ITEMS

def save_grocery(items):
    with open(GROCERY_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)

def generate_autopilot_order(items):
    order_list = []
    for item in items:
        if item.get("auto_reorder", True) and item["qty"] <= item["min_qty"]:
            needed = round(max(item["min_qty"] * 2 - item["qty"], item["min_qty"]), 2)
            order_list.append({
                "name": item["name"],
                "current_qty": item["qty"],
                "order_qty": needed,
                "unit": item["unit"]
            })
    return order_list

def grocery_autopilot_hub():
    while True:
        items = load_grocery()
        print("\n=== 19. AUTO GROCERY & HOUSEHOLD AUTOPILOT ===")
        print("1. View Stock & Autopilot Status")
        print("2. Update Item Stock (Consume / Restock)")
        print("3. Add New Household Item")
        print("4. Generate Auto-Order List Now")
        print("5. Back to Main Menu")
        sub = input("Select: ").strip()

        if sub == "1":
            print("\n--- CURRENT HOUSEHOLD STOCK ---")
            for i, it in enumerate(items, 1):
                status = "LOW / AUTO-REORDER" if it["qty"] <= it["min_qty"] else "OK"
                print(f"{i}. {it['name']} -> {it['qty']} {it['unit']} (Min: {it['min_qty']} {it['unit']}) [{status}]")

        elif sub == "2":
            for i, it in enumerate(items, 1):
                print(f"{i}. {it['name']} (Current: {it['qty']} {it['unit']})")
            try:
                idx = int(input("Select item number: ").strip()) - 1
                if 0 <= idx < len(items):
                    new_qty = float(input("Enter new stock quantity: ").strip())
                    items[idx]["qty"] = new_qty
                    save_grocery(items)
                    print("Stock updated!")
                else:
                    print("Invalid item number.")
            except ValueError:
                print("Enter a valid number.")

        elif sub == "3":
            name = input("Item name: ").strip()
            unit = input("Unit (kg/L/pcs): ").strip() or "pcs"
            try:
                qty = float(input("Current quantity: ").strip())
                min_qty = float(input("Minimum stock alert level: ").strip())
                if name:
                    items.append({
                        "name": name,
                        "qty": qty,
                        "min_qty": min_qty,
                        "unit": unit,
                        "auto_reorder": True
                    })
                    save_grocery(items)
                    print("Added to Autopilot!")
            except ValueError:
                print("Invalid numbers.")

        elif sub == "4":
            orders = generate_autopilot_order(items)
            print(f"\n--- AUTOPILOT ORDER LIST ({datetime.now().strftime('%Y-%m-%d %H:%M')}) ---")
            if not orders:
                print("All items are above minimum stock. No order needed right now.")
            else:
                for i, o in enumerate(orders, 1):
                    print(f"{i}. {o['name']}: Order +{o['order_qty']} {o['unit']} (Stock was {o['current_qty']} {o['unit']})")

        elif sub == "5":
            break
        else:
            print("Invalid option.")

import os

os.environ["OPENROUTER_API_KEY"] = "sk-or-v1-உங்களுடைய-OpenRouter-Key"

openrouter_status = "AVAILABLE" if os.getenv("OPENROUTER_API_KEY") else "NOT SAVED"
print(f"OpenRouter Key: {openrouter_status}")

grocery_autopilot_hub()
