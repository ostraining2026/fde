# Let's Build on AWS series
## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Cost Estimates](#cost-estimates)
- [Getting Started](#getting-started)
- [Run Locally (no AWS account)](#run-locally-no-aws-account)

## Architecture Overview

This project demonstrates a complete cloud-native microservices based application where we will have Frontend layer, Backend layer, Database layer, Access Layer and Integration layer.

Below is the architecture for this application:
<img width="800" height="450" alt="image" src="images/f4059007-aea1-4a75-9a2f-9178a86cd373.png" />

### AWS Services
- **Frontend**: S3 + CloudFront + Route53
- **API Layer**: API Gateway (HTTP API) + VPC Link + ALB
- **Compute**: ECS/Fargate
- **Authentication**: Cognito User Pools
- **Databases**: DynamoDB and RDS PostgreSQL
- **Messaging**: SNS + SQS (+SES)
- **Networking**: VPC, Subnets, Security Groups, NAT Gateway
- **Logs and Management**: CloudWatch, Systems Manager
- **Security**: IAM

## Project Structure

```
aws/
├── services/                    # Backend microservices
│   ├── product-service/         # Python FastAPI
│   ├── cart-service/            # Python FastAPI
│   ├── user-service/            # Python FastAPI
│   └── order-service/           # Python FastAPI
├── frontend/
│   └── react-app/               # React application
├── data/                        # Product data + S3 upload scripts
├── deployment/                  # AWS deployment guides
│   ├── README.md                # Deployment overview
│   └── module*.md               # Step-by-step modules
└── install-prerequisites.sh     # Tool installation script
```

### Microservices
- **Product Service** - Product catalog management (DynamoDB)
- **Cart Service** - Shopping cart operations (DynamoDB)  
- **User Service** - User profile management (RDS PostgreSQL)
- **Order Service** - Order processing and orchestration (RDS PostgreSQL)
- **Notification Service** - Asynchronous email notifications (SNS/SQS/SES)

### AWS Deployment

We will deploy this eCommerce application to AWS by going module-by-module as follows:
- Module 0: Prerequisites
- Module 1: Networking (VPC, Subnets, Security Groups)
- Module 2: Authentication (Cognito)
- Module 3: Frontend Infrastructure (S3, CloudFront)
- Module 4: Data Layer (RDS, DynamoDB)
- Module 5: Container Deployment (ECR, ECS/Fargate, ALB)
- Module 6: API Gateway (HTTP API, VPC Link)
- Module 7: Frontend-Backend Integration
- Module 8: Notification (SNS, SQS)
- Module 9: Custom Domain & SSL (Route53, ACM)
- Module 10: Cleanup

**Time required**: 4-5 hours

## Cost Estimates

- **AWS Deployment** (4-hour session): ~$1-2 (If you have new AWS account and free credits, there will be no cost).
<img width="470" height="527" alt="cost-breakdown" src="images/ab09b0a1-c74d-4c7a-be01-ef349e7829d9.png" />

Note: The EC2 and EC2-other cost that you see above is for a different project I was doing, so you can omit these cost from above estimates.

**If completed in 4 hours:** ~$1.3-1.8  

> **Note**: Remember to clean up AWS resources after learning to avoid ongoing charges.

## Getting Started

1. Proceed to [AWS Deployment](deployment/README.md)
2. Clean up resources after learning

Happy Learning!

## Run Locally (no AWS account)

You can run the whole application on your own machine for free. Requires Docker (with Compose) and Node.js.

```bash
# 1. Backend: Postgres, an in-memory DynamoDB/SNS/SQS emulator (moto), and the 4 services
docker compose up -d --build
docker compose logs seed          # should end with "Seeding complete."

# 2. Frontend (separate terminal)
cd frontend/react-app
npm install
npm start                         # http://localhost:3000
```

Stop with `docker compose down`; add `-v` to also delete the local database.

| AWS piece | Locally |
|---|---|
| ECS/Fargate + ALB | the four service containers (ports 8001-8004, Swagger at `/docs`) |
| RDS PostgreSQL | `postgres` container (host port 5433) |
| DynamoDB, SNS, SQS | `moto` container (port 5000); `data/seed-local.py` creates the tables and loads the products |
| API Gateway | dev proxy in `frontend/react-app/src/setupProxy.js` (`/api/*`) |
| S3 + CloudFront (product images) | served from `data/product-images` by the dev server |
| Cognito | **bypassed**: `.env.development` sets `REACT_APP_LOCAL_MODE=true`, so you are always the mock user `test-user-123` (no sign-up/sign-in) |
| SSM Parameter Store | not used (`ENVIRONMENT=local`) |

Limitations: no real login, and SNS does not send real email. To see the order event that would go to the shipping vendor, read the SQS queue:
`aws --endpoint-url http://localhost:5000 --region us-east-1 sqs receive-message --queue-url http://localhost:5000/000000000000/ecommerce-order-shipping`
(with dummy credentials, e.g. `AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test`).

The AWS deployment path is unchanged: `npm run build` does not read `.env.development`, so deployed builds still use Cognito and API Gateway.
