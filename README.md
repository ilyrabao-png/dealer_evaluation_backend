# Dealer Evaluation backends

Based on IBM Skills Network's official starter. Includes a Python product
catalogue and a Node.js dealer pricing API backed by the original JSON data.
The catalogue's Tech City spelling has been aligned with the pricing service.

## Local run

Create a Python virtual environment and install products_list/requirements.txt.
Run python products_list/app.py for the catalogue at http://127.0.0.1:5000.
In dealer_details, run npm ci then npm start for pricing at port 8080.
Run the companion frontend at port 5001:
https://github.com/ilyrabao-png/dealer_evaluation_frontend

## Endpoints

- GET /products returns four product names.
- GET /getdealers/<product> returns the suppliers for a product (Python).
- GET /price/<dealer>/<product> returns one dealer's price (Node).
- GET /allprice/<product> returns every matching dealer price (Node).
- GET /health reports the health of either service.

Both services support browser CORS requests. Unknown items return HTTP 404.
The Node service checks own properties to reject prototype names as products.

## Verification

Start the frontend and both backends, then run:

    python -m unittest discover -s tests -v

Eight integration tests passed against actual local HTTP services. The tests
check all catalogue suppliers, prices, missing items, CORS and frontend wiring.
Container builds and IBM Code Engine deployment have not been run. Deployment
instructions and screenshot status are in the companion frontend repository.
