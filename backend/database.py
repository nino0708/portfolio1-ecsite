import boto3
import os

# 環境変数から取得（EC2のIAMロールを使う場合はキー不要）
AWS_REGION = os.getenv("AWS_REGION", "ap-northeast-1")

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

# テーブル定義
USERS_TABLE = "ec_users"
PRODUCTS_TABLE = "ec_products"
CART_TABLE = "ec_cart"
ORDERS_TABLE = "ec_orders"


def get_table(table_name: str):
    return dynamodb.Table(table_name)
