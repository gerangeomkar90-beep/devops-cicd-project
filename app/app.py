import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "local-development-only")

MENU = [
    {"id": 1, "name": "Maharashtrian Mini Thali", "category": "Lunch", "price": 129, "tag": "Bestseller", "desc": "Chapati, seasonal bhaji, dal, rice, pickle", "image": "https://images.unsplash.com/photo-1546833999-b9f581a1996d?auto=format&fit=crop&w=900&q=85"},
    {"id": 2, "name": "Homestyle Veg Thali", "category": "Lunch", "price": 159, "tag": "Balanced meal", "desc": "2 chapatis, 2 sabzis, dal, rice and salad", "image": "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=900&q=85"},
    {"id": 3, "name": "Paneer Tikka Bowl", "category": "Dinner", "price": 189, "tag": "Chef's pick", "desc": "Smoky paneer, jeera rice, fresh salad", "image": "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?auto=format&fit=crop&w=900&q=85"},
    {"id": 4, "name": "Dal Khichdi Comfort Box", "category": "Dinner", "price": 119, "tag": "Comfort food", "desc": "Slow-cooked dal khichdi with ghee and papad", "image": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=900&q=85"},
    {"id": 5, "name": "Poha Breakfast Box", "category": "Breakfast", "price": 69, "tag": "Fresh morning", "desc": "Indori-style poha, sev, lemon and coriander", "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?auto=format&fit=crop&w=900&q=85"},
    {"id": 6, "name": "Idli Sambar Combo", "category": "Breakfast", "price": 89, "tag": "Light & tasty", "desc": "Soft idlis, hot sambar and coconut chutney", "image": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&w=900&q=85"},
]


@app.route("/health", methods=["GET"])
def health():
    return {"status": "healthy"}, 200

def cart_items():
    cart = session.get("cart", {})
    items = []
    total = 0
    for item_id, qty in cart.items():
        product = next((x for x in MENU if x["id"] == int(item_id)), None)
        if product:
            row = dict(product)
            row["qty"] = int(qty)
            row["subtotal"] = row["price"] * row["qty"]
            items.append(row)
            total += row["subtotal"]
    return items, total

@app.route("/")
def home():
    items, total = cart_items()
    return render_template("index.html", menu=MENU, cart_count=sum(x["qty"] for x in items), cart_total=total, year=datetime.now().year)

@app.post("/add/<int:item_id>")
def add_to_cart(item_id):
    if not any(x["id"] == item_id for x in MENU):
        flash("That meal is not available right now.", "error")
        return redirect(url_for("home") + "#menu")
    cart = session.get("cart", {})
    key = str(item_id)
    cart[key] = int(cart.get(key, 0)) + 1
    session["cart"] = cart
    product = next(x for x in MENU if x["id"] == item_id)
    flash(f'{product["name"]} added to your bag.', "success")
    return redirect(url_for("home") + "#menu")

@app.post("/remove/<int:item_id>")
def remove_from_cart(item_id):
    cart = session.get("cart", {})
    cart.pop(str(item_id), None)
    session["cart"] = cart
    return redirect(url_for("home") + "#cart")

@app.post("/checkout")
def checkout():
    items, total = cart_items()
    if not items:
        flash("Add a meal to your bag before checkout.", "error")
        return redirect(url_for("home") + "#menu")
    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()
    if not name or not phone or not address:
        flash("Please fill in your name, phone and delivery address.", "error")
        return redirect(url_for("home") + "#cart")
    # Demo checkout: no real payment or order database is connected.
    session["last_order"] = {"name": name, "total": total, "items": len(items)}
    session["cart"] = {}
    flash(f"Thanks {name}! Your demo order request was received. No payment was charged.", "success")
    return redirect(url_for("home") + "#cart")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)


