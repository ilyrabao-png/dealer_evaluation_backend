"""Product catalogue and supplying dealers, backed by the lab JSON data."""
import json
import os
from pathlib import Path
from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
DATA = json.loads(Path(__file__).with_name("products.json").read_text())


@app.get("/health")
def health():
    return {"status": "ok", "service": "products"}


@app.get("/products")
def get_products():
    return jsonify(products=[item["product"] for item in DATA["products"]])


@app.get("/getdealers/<product>")
def get_dealers(product):
    for item in DATA["products"]:
        if item["product"] == product:
            return jsonify(dealers=item["Dealers"])
    return jsonify(message="Could not find dealers for this product"), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")), debug=False)
