import os
import requests
from flask import Flask, jsonify, request, render_template
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Local: SQLite file. Deployed: set DATABASE_URL to a hosted Postgres URL.
db_url = os.environ.get("DATABASE_URL", "sqlite:///products.db")
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg2://", 1)
elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
db = SQLAlchemy(app)

# Partner's base URL and endpoint path. Set as environment variables when deployed.
PARTNER_API_URL = os.environ.get("PARTNER_API_URL", "http://127.0.0.1:5001").rstrip("/")
PARTNER_API_PATH = os.environ.get("PARTNER_API_PATH", "/api/customers")
if not PARTNER_API_PATH.startswith("/"):
    PARTNER_API_PATH = "/" + PARTNER_API_PATH


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), default="")
    price = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(3), default="EUR")
    stock = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "price": self.price,
            "currency": self.currency,
            "stock": self.stock,
        }


with app.app_context():
    db.create_all()
    if Product.query.count() == 0:  # seed sample data
        db.session.add_all([
            Product(name="Mechanical Keyboard", description="75% layout", price=89.99, stock=14),
            Product(name="USB-C Hub", description="7-in-1", price=34.50, stock=40),
        ])
        db.session.commit()


# ---------- REST API (returns ONLY our own products) ----------
@app.route("/api/products", methods=["GET"])
def list_products():
    return jsonify([p.to_dict() for p in Product.query.all()])


@app.route("/api/products/<int:pid>", methods=["GET"])
def get_product(pid):
    p = db.session.get(Product, pid)
    if not p:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(p.to_dict())


@app.route("/api/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True) or {}
    if not data.get("name") or data.get("price") is None:
        return jsonify({"error": "name and price are required"}), 400
    p = Product(
        name=data["name"],
        description=data.get("description", ""),
        price=float(data["price"]),
        currency=data.get("currency", "EUR"),
        stock=int(data.get("stock", 0)),
    )
    db.session.add(p)
    db.session.commit()
    return jsonify(p.to_dict()), 201


@app.route("/api/products/<int:pid>", methods=["PUT"])
def update_product(pid):
    p = db.session.get(Product, pid)
    if not p:
        return jsonify({"error": "Product not found"}), 404
    data = request.get_json(silent=True) or {}
    p.name = data.get("name", p.name)
    p.description = data.get("description", p.description)
    p.price = float(data.get("price", p.price))
    p.currency = data.get("currency", p.currency)
    p.stock = int(data.get("stock", p.stock))
    db.session.commit()
    return jsonify(p.to_dict())


@app.route("/api/products/<int:pid>", methods=["DELETE"])
def delete_product(pid):
    p = db.session.get(Product, pid)
    if not p:
        return jsonify({"error": "Product not found"}), 404
    db.session.delete(p)
    db.session.commit()
    return jsonify({"message": "Deleted"}), 200


# ---------- Backend call to the partner's API ----------
@app.route("/api/external-products", methods=["GET"])
def external_products():
    """Our backend calls the partner's REST API. The browser calls this route."""
    try:
        r = requests.get(f"{PARTNER_API_URL}{PARTNER_API_PATH}", timeout=8)
        r.raise_for_status()
        return jsonify({"available": True, "products": r.json()})
    except Exception as e:
        print("Partner API error:", e)
        return jsonify({"available": False, "products": []})


# ---------- Web UI ----------
@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)