'use strict';
const express = require('express');
const cors = require('cors');
const { dealers } = require('./utils/dealers.json');
const app = express();
app.disable('x-powered-by');
app.use(cors());
const hasProduct = (dealer, product) => Object.hasOwn(dealer.products, product);

app.get('/health', (_request, response) => response.json({status: 'ok', service: 'pricing'}));
app.get('/price/:dealer/:product', (request, response) => {
  const dealer = dealers.find(item => item.Dealer === request.params.dealer);
  const product = request.params.product;
  if (!dealer || !hasProduct(dealer, product)) {
    return response.status(404).json({message: 'The product is not available with this dealer'});
  }
  const price = dealer.products[product];
  return response.json({dealer: dealer.Dealer, product, price,
    message: `${product} costs ${price} at ${dealer.Dealer}`});
});
app.get('/allprice/:product', (request, response) => {
  const prices = dealers.filter(dealer => hasProduct(dealer, request.params.product))
    .map(dealer => ({key: dealer.Dealer, value: dealer.products[request.params.product]}));
  if (!prices.length) return response.status(404).json({message: 'Unknown product'});
  return response.json({product: request.params.product, prices});
});
if (require.main === module) {
  const port = Number(process.env.PORT || 8080);
  app.listen(port, '0.0.0.0', () => console.log(`Dealer pricing listening on port ${port}`));
}
module.exports = app;
