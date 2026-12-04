"""Real HTTP integration checks. Start all three services before running."""
import json
import unittest
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen


def fetch(port, path, origin=None):
    request = Request(f"http://127.0.0.1:{port}{path}")
    if origin:
        request.add_header("Origin", origin)
    with urlopen(request, timeout=5) as response:
        return response.read().decode(), response.headers


def api(port, path):
    return json.loads(fetch(port, path)[0])


class DealerIntegration(unittest.TestCase):
    def test_three_live_health_checks(self):
        for port, service in [(5000, "products"), (8080, "pricing"), (5001, "frontend")]:
            with self.subTest(service=service):
                self.assertEqual(api(port, "/health"), {"status": "ok", "service": service})

    def test_four_products_preloaded(self):
        self.assertEqual(api(5000, "/products")["products"],
                         ["Headphones", "Laptop", "Mouse", "Printer"])

    def test_each_catalog_dealer_has_a_price(self):
        for product in api(5000, "/products")["products"]:
            dealers = api(5000, "/getdealers/" + quote(product))["dealers"]
            prices = api(8080, "/allprice/" + quote(product))["prices"]
            self.assertEqual(set(dealers), {price["key"] for price in prices})
            for dealer in dealers:
                with self.subTest(product=product, dealer=dealer):
                    offer = api(8080, "/price/" + quote(dealer) + "/" + quote(product))
                    self.assertEqual(offer["dealer"], dealer)
                    self.assertEqual(offer["product"], product)
                    self.assertRegex(offer["price"], r"^\$\d+$")
                    self.assertEqual(offer["price"], next(item["value"] for item in prices if item["key"] == dealer))

    def test_tech_city_laptop_price(self):
        self.assertEqual(api(8080, "/price/Tech%20City/Laptop")["price"], "$850")

    def test_unknown_products_return_404(self):
        for port, path in [(5000, "/getdealers/Unknown"), (8080, "/allprice/Unknown"),
                           (8080, "/price/Unknown/Laptop")]:
            with self.subTest(path=path):
                with self.assertRaises(HTTPError) as error:
                    fetch(port, path)
                self.assertEqual(error.exception.code, 404)

    def test_object_property_names_are_not_products(self):
        for product in ["constructor", "__proto__"]:
            with self.subTest(product=product):
                with self.assertRaises(HTTPError) as error:
                    fetch(8080, "/price/Tech%20City/" + product)
                self.assertEqual(error.exception.code, 404)

    def test_both_apis_allow_frontend_origin(self):
        for port, path in [(5000, "/products"), (8080, "/allprice/Laptop")]:
            _, headers = fetch(port, path, origin="http://127.0.0.1:5001")
            self.assertIn(headers.get("Access-Control-Allow-Origin"),
                          ["*", "http://127.0.0.1:5001"])

    def test_frontend_points_to_running_apis(self):
        page, _ = fetch(5001, "/")
        self.assertIn('const produrl = "http://127.0.0.1:5000"', page)
        self.assertIn('const dealerurl = "http://127.0.0.1:8080"', page)
        self.assertNotIn("{{ products_url", page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
