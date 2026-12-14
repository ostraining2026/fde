"""Seed the local emulator (moto) used by docker-compose.yml.

Local replacement for load-products.sh, which needs the real AWS CLI and jq.
It creates the same resources the deployment modules create in AWS:

  * DynamoDB tables  ecommerce-products, ecommerce-cart
  * the 20 sample products from products.json
  * SNS topic        order-events           (published to by the order service)
  * SQS queue        ecommerce-order-shipping, subscribed to the topic

Safe to run more than once. Re-running reloads the products, which resets stock.
products.json itself is not modified: image_url is rewritten in memory to point at
the local dev server (/images/products/<id>.jpg) instead of S3/CloudFront.
"""
import json
import os
import sys
import time
from decimal import Decimal
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError

ENDPOINT = os.getenv("MOTO_ENDPOINT", "http://localhost:5000")
REGION = os.getenv("AWS_REGION", "us-east-1")
PRODUCTS_TABLE = os.getenv("PRODUCTS_TABLE", "ecommerce-products")
CARTS_TABLE = os.getenv("CARTS_TABLE", "ecommerce-cart")
TOPIC_NAME = os.getenv("SNS_TOPIC_NAME", "order-events")
QUEUE_NAME = os.getenv("SQS_QUEUE_NAME", "ecommerce-order-shipping")
IMAGE_PREFIX = "/images/products"
PRODUCTS_FILE = Path(__file__).with_name("products.json")

# Must match the default SNS_TOPIC_ARN in services/order-service/config.py.
EXPECTED_TOPIC_ARN = f"arn:aws:sns:{REGION}:000000000000:{TOPIC_NAME}"


def aws(service, resource=False):
    factory = boto3.resource if resource else boto3.client
    return factory(
        service,
        endpoint_url=ENDPOINT,
        region_name=REGION,
        aws_access_key_id="test",
        aws_secret_access_key="test",
    )


def wait_for_emulator(timeout=90):
    ddb = aws("dynamodb")
    deadline = time.time() + timeout
    while True:
        try:
            ddb.list_tables()
            return
        except (BotoCoreError, ClientError) as exc:
            if time.time() > deadline:
                sys.exit(f"Emulator at {ENDPOINT} did not become ready: {exc}")
            time.sleep(1)


def ensure_table(name, key_name):
    ddb = aws("dynamodb")
    try:
        ddb.describe_table(TableName=name)
        print(f"  table {name}: already exists")
        return
    except ClientError as exc:
        if exc.response["Error"]["Code"] != "ResourceNotFoundException":
            raise
    ddb.create_table(
        TableName=name,
        AttributeDefinitions=[{"AttributeName": key_name, "AttributeType": "S"}],
        KeySchema=[{"AttributeName": key_name, "KeyType": "HASH"}],
        BillingMode="PAY_PER_REQUEST",
    )
    ddb.get_waiter("table_exists").wait(TableName=name)
    print(f"  table {name}: created")


def load_products():
    # parse_float=Decimal because DynamoDB rejects Python floats.
    products = json.loads(PRODUCTS_FILE.read_text(encoding="utf-8"), parse_float=Decimal)
    table = aws("dynamodb", resource=True).Table(PRODUCTS_TABLE)
    with table.batch_writer() as batch:
        for product in products:
            product["image_url"] = f"{IMAGE_PREFIX}/{product['product_id']}.jpg"
            batch.put_item(Item=product)
    print(f"  loaded {len(products)} products into {PRODUCTS_TABLE}")


def ensure_messaging():
    sns, sqs = aws("sns"), aws("sqs")
    topic_arn = sns.create_topic(Name=TOPIC_NAME)["TopicArn"]
    queue_url = sqs.create_queue(QueueName=QUEUE_NAME)["QueueUrl"]
    queue_arn = sqs.get_queue_attributes(
        QueueUrl=queue_url, AttributeNames=["QueueArn"]
    )["Attributes"]["QueueArn"]
    sns.subscribe(TopicArn=topic_arn, Protocol="sqs", Endpoint=queue_arn)
    print(f"  topic {topic_arn}")
    print(f"  queue {queue_url}  (subscribed to the topic)")
    if topic_arn != EXPECTED_TOPIC_ARN:
        print(
            f"  WARNING: topic ARN differs from the order-service default {EXPECTED_TOPIC_ARN}.\n"
            "           Set SNS_TOPIC_ARN for order-service in docker-compose.yml to the ARN above."
        )


def main():
    print(f"Seeding emulator at {ENDPOINT} (region {REGION})")
    wait_for_emulator()
    print("DynamoDB")
    ensure_table(PRODUCTS_TABLE, "product_id")
    ensure_table(CARTS_TABLE, "user_id")
    load_products()
    print("SNS / SQS")
    ensure_messaging()
    print("Seeding complete.")


if __name__ == "__main__":
    main()
