# Configuration: running the project on another laptop

This guide sets up the whole application locally on a new machine. It does not use AWS: no AWS account, AWS CLI, Python or local Postgres is needed.

## 1. Install the tools

- **Docker Desktop** (includes Docker Compose)
- **Node.js 18 or newer** (tested with Node 24)
- **Free ports:** 8001-8004, 5000, 5433 and 3000. If 3000 is busy, see [Port 3000 is already in use](#troubleshooting).

## 2. Get the project onto the laptop

Choose one of the two ways.

**Option A: copy the folder** (simplest)
- Copy the `aws` project folder by USB, zip or cloud drive.
- **Leave out `frontend/react-app/node_modules`.** It is large and breaks when copied or synced. Step 4 rebuilds it.

**Option B: git clone**
- The local-run files must be committed and pushed first, or the clone will not contain them: `docker-compose.yml`, `data/seed-local.py`, `frontend/react-app/.env.development`, `frontend/react-app/src/setupProxy.js`, and the changes to `src/App.js`, `src/api.js` and `package.json`.
- Product images are **not** stored in git (`data/.gitignore` excludes `product-images/`). Fetch them with `data/download-product-images.sh`, or copy the `data/product-images` folder from the other machine. Without them the product photos will be missing.

## 3. Start the backend

From the project folder:

```bash
docker compose up -d --build
docker compose logs seed
```

The first run downloads images, which takes a few minutes. Wait until the seed log ends with `Seeding complete.`

## 4. Start the frontend

```bash
cd frontend/react-app
npm install
npm start
```

Open http://localhost:3000.

## Reference

### Backend URLs

| What | URL |
|---|---|
| Products | http://localhost:8001/products (Swagger at `/docs`) |
| Cart | http://localhost:8002/cart |
| Users | http://localhost:8003/users/profile |
| Orders | http://localhost:8004/orders |
| DynamoDB, SNS and SQS emulator (moto) | http://localhost:5000 |
| Postgres | `localhost:5433`, database `ecommercedb`, user and password `postgres` |

The React app does not call these ports directly. It calls `/api/...` on its own address, and the dev server forwards each path to the right service.

### Configuration files

| File | Purpose |
|---|---|
| `docker-compose.yml` | Defines the Postgres, moto and four service containers and their settings. |
| `data/seed-local.py` | Creates the DynamoDB tables, loads `data/products.json`, and creates the SNS topic and SQS queue. |
| `frontend/react-app/.env.development` | Turns on local mode (`REACT_APP_LOCAL_MODE=true`) and points the app at `/api`. Read by `npm start` only, never by `npm run build`. |
| `frontend/react-app/src/setupProxy.js` | Dev proxy that forwards `/api/*` to the services and serves the product images. |

### Local mode

- There is no sign-up or sign-in. Every request runs as the mock user `test-user-123`.
- SNS does not send real email. Order messages go to the SQS queue `ecommerce-order-shipping`.
- To use the real Cognito and API Gateway setup from `npm start`, create `frontend/react-app/.env.development.local` containing `REACT_APP_LOCAL_MODE=false`.

## Everyday commands

Run these from the project folder.

| Task | Command |
|---|---|
| See container status | `docker compose ps` |
| Follow a service's logs | `docker compose logs -f order-service` |
| Rebuild after editing a service | `docker compose up -d --build` |
| Reload the sample data | `docker compose run --rm seed` |
| Stop everything | `docker compose down` |
| Stop and delete the local database | `docker compose down -v` |

## Troubleshooting

- **Port 3000 is already in use.** Start the frontend on another port. In PowerShell: `$env:PORT = 3001; npm start`. On Mac or Linux: `PORT=3001 npm start`.
- **Products or carts are empty after a restart.** The moto container keeps its data in memory, so a restart wipes it. Run `docker compose run --rm seed` to reload it. Postgres data (users and orders) is kept in a Docker volume and survives restarts.
- **`npm start` fails with `Cannot find module 'webpack'`.** `node_modules` is incomplete, usually because it was copied or synced by OneDrive. Delete `frontend/react-app/node_modules` and run `npm install` again, preferably outside a OneDrive folder.
- **A change to a service has no effect.** The service code is built into the Docker images. Run `docker compose up -d --build`.
- **Product photos are missing.** `data/product-images` is empty or absent. See Option B in step 2.
