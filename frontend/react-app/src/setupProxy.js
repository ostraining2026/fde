// Picked up automatically by `npm start` (react-scripts). Development only; it is not part
// of the production build.
//
// Stands in for API Gateway when running against the docker-compose backend:
//   /api/products -> product-service :8001     /api/users  -> user-service  :8003
//   /api/cart     -> cart-service    :8002     /api/orders -> order-service :8004
// The /api prefix keeps these from colliding with the React Router pages /cart and /orders.
// Because the browser only talks to the dev server (same origin), no CORS setup is needed.
//
// Also serves the product photos in data/product-images at /images/products, which is where
// data/seed-local.py points each product's image_url.
const path = require('path');
const express = require('express');
const { createProxyMiddleware } = require('http-proxy-middleware');

const SERVICES = {
  '/api/products': 'http://localhost:8001',
  '/api/cart': 'http://localhost:8002',
  '/api/users': 'http://localhost:8003',
  '/api/orders': 'http://localhost:8004',
};

module.exports = function setupProxy(app) {
  Object.entries(SERVICES).forEach(([prefix, target]) => {
    app.use(
      prefix,
      createProxyMiddleware({
        target,
        changeOrigin: true,
        // http-proxy-middleware v2 rewrites the full original URL (including the mount
        // path), so this turns /api/products/prod-001 into /products/prod-001.
        pathRewrite: { '^/api': '' },
      })
    );
  });

  app.use(
    '/images/products',
    express.static(path.resolve(__dirname, '../../../data/product-images'))
  );
};
