import json
import os
import sys
import datetime
import random
import math
import re

orders = []
DATA_FILE = "orders.json"
VAT = 0.12


def add_order(customer, items, city, promo=None, paid=False, notes=[]):
    global orders
    if customer == "":
        print("Customer required")
        return None
    if len(items) == 0:
        print("Items required")
        return None
    total = 0
    for item in items:
        if "name" not in item or "price" not in item or "qty" not in item:
            print("Bad item")
            return None
        if item["price"] < 0 or item["qty"] <= 0:
            print("Bad price or quantity")
            return None
        total = total + item["price"] * item["qty"]
    if promo == "WELCOME":
        total = total * 0.9
    elif promo == "SAVE15":
        total = total * 0.85
    elif promo == "VIP":
        total = total * 0.8
    elif promo == "STUDENT":
        total = total * 0.95
    elif promo == "BLACKFRIDAY":
        total = total * 0.7
    else:
        total = total
    if city == "Almaty":
        delivery = 700
    elif city == "Astana":
        delivery = 1000
    elif city == "Shymkent":
        delivery = 900
    elif city == "Karaganda":
        delivery = 1100
    elif city == "Aktau":
        delivery = 1500
    else:
        delivery = 2000
    if total > 50000:
        delivery = 0
    elif total > 30000:
        delivery = delivery * 0.5
    if paid == True:
        status = "paid"
    else:
        status = "new"
    if promo == "WELCOME":
        label = "Welcome discount"
    elif promo == "SAVE15":
        label = "Save fifteen"
    elif promo == "VIP":
        label = "VIP discount"
    elif promo == "STUDENT":
        label = "Student discount"
    elif promo == "BLACKFRIDAY":
        label = "Black Friday"
    else:
        label = "No discount"
    order = {
        "id": random.randint(1000, 9999),
        "customer": customer,
        "items": items,
        "city": city,
        "subtotal": round(total, 2),
        "delivery": round(delivery, 2),
        "total": round(total + delivery, 2),
        "status": status,
        "promo": promo,
        "promo_label": label,
        "created_at": str(datetime.datetime.now()),
        "notes": notes,
    }
    orders.append(order)
    try:
        f = open(DATA_FILE, "w", encoding="utf-8")
        json.dump(orders, f, ensure_ascii=False, indent=2)
        f.close()
    except:
        print("Save failed")
    return order


def find_order(order_id):
    for order in orders:
        if order["id"] == order_id:
            return order
    return None


def cancel_order(order_id):
    for order in orders:
        if order["id"] == order_id:
            if order["status"] == "paid":
                print("Paid order cannot be cancelled")
                return False
            order["status"] = "cancelled"
            try:
                f = open(DATA_FILE, "w", encoding="utf-8")
                json.dump(orders, f, ensure_ascii=False, indent=2)
                f.close()
            except:
                print("Save failed")
            return True
    return False


def change_status(order_id, status):
    if status == "new":
        value = "new"
    elif status == "paid":
        value = "paid"
    elif status == "processing":
        value = "processing"
    elif status == "shipped":
        value = "shipped"
    elif status == "delivered":
        value = "delivered"
    elif status == "cancelled":
        value = "cancelled"
    else:
        print("Unknown status")
        return False
    for order in orders:
        if order["id"] == order_id:
            order["status"] = value
            try:
                f = open(DATA_FILE, "w", encoding="utf-8")
                json.dump(orders, f, ensure_ascii=False, indent=2)
                f.close()
            except:
                print("Save failed")
            return True
    return False


def report():
    result = {"count": len(orders), "revenue": 0, "cancelled": 0, "paid": 0}
    for order in orders:
        if order["status"] != "cancelled":
            result["revenue"] += order["total"]
        if order["status"] == "cancelled":
            result["cancelled"] += 1
        if order["status"] == "paid":
            result["paid"] += 1
    return result


def search_orders(query):
    found = []
    for order in orders:
        if query.lower() in order["customer"].lower() or query in str(order["id"]):
            found.append(order)
    return found


def load_orders():
    global orders
    if os.path.exists(DATA_FILE):
        try:
            f = open(DATA_FILE, "r", encoding="utf-8")
            orders = json.load(f)
            f.close()
        except:
            orders = []
    return orders


def print_order(order):
    if order is None:
        print("Order not found")
        return
    print("=" * 40)
    print("ORDER", order["id"])
    print("Customer:", order["customer"])
    print("City:", order["city"])
    print("Status:", order["status"])
    print("Items:")
    for item in order["items"]:
        print(item["name"], item["qty"], "x", item["price"])
    print("Subtotal:", order["subtotal"])
    print("Delivery:", order["delivery"])
    print("Total:", order["total"])
    print("Promo:", order["promo_label"])
    print("Created:", order["created_at"])
    print("=" * 40)


def menu():
    load_orders()
    while True:
        print("\nORDER SERVICE")
        print("1. Add order")
        print("2. List orders")
        print("3. Find order")
        print("4. Cancel order")
        print("5. Change status")
        print("6. Report")
        print("0. Exit")
        choice = input("Choose: ")
        if choice == "1":
            customer = input("Customer: ")
            city = input("City: ")
            name = input("Product: ")
            price = float(input("Price: "))
            qty = int(input("Quantity: "))
            promo = input("Promo: ")
            paid = input("Paid? y/n: ") == "y"
            order = add_order(customer, [{"name": name, "price": price, "qty": qty}], city, promo, paid)
            print_order(order)
        elif choice == "2":
            for order in orders:
                print_order(order)
        elif choice == "3":
            order_id = int(input("Order ID: "))
            print_order(find_order(order_id))
        elif choice == "4":
            order_id = int(input("Order ID: "))
            print(cancel_order(order_id))
        elif choice == "5":
            order_id = int(input("Order ID: "))
            status = input("Status: ")
            print(change_status(order_id, status))
        elif choice == "6":
            print(report())
        elif choice == "0":
            break
        else:
            print("Wrong choice")


if __name__ == "__main__":
    menu()
