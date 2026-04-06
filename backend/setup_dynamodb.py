"""
DynamoDBテーブルを作成するセットアップスクリプト
初回デプロイ時に一度だけ実行してください
"""
import boto3
import os

AWS_REGION = os.getenv("AWS_REGION", "ap-northeast-1")
dynamodb = boto3.client("dynamodb", region_name=AWS_REGION)


def create_users_table():
    dynamodb.create_table(
        TableName="ec_users",
        KeySchema=[{"AttributeName": "user_id", "KeyType": "HASH"}],
        AttributeDefinitions=[
            {"AttributeName": "user_id", "AttributeType": "S"},
            {"AttributeName": "email", "AttributeType": "S"}
        ],
        GlobalSecondaryIndexes=[{
            "IndexName": "email-index",
            "KeySchema": [{"AttributeName": "email", "KeyType": "HASH"}],
            "Projection": {"ProjectionType": "ALL"},
           
        }],
 
    )
    print("✅ ec_users テーブル作成完了")


def create_products_table():
    dynamodb.create_table(
        TableName="ec_products",
        KeySchema=[{"AttributeName": "product_id", "KeyType": "HASH"}],
        AttributeDefinitions=[
            {"AttributeName": "product_id", "AttributeType": "S"},
            {"AttributeName": "category", "AttributeType": "S"}
        ],
        GlobalSecondaryIndexes=[{
            "IndexName": "category-index",
            "KeySchema": [{"AttributeName": "category", "KeyType": "HASH"}],
            "Projection": {"ProjectionType": "ALL"},
       
        }],

    )
    print("✅ ec_products テーブル作成完了")


def create_cart_table():
    dynamodb.create_table(
        TableName="ec_cart",
        KeySchema=[
            {"AttributeName": "user_id", "KeyType": "HASH"},
            {"AttributeName": "product_id", "KeyType": "RANGE"}
        ],
        AttributeDefinitions=[
            {"AttributeName": "user_id", "AttributeType": "S"},
            {"AttributeName": "product_id", "AttributeType": "S"}
        ],

    )
    print("✅ ec_cart テーブル作成完了")


def create_orders_table():
    dynamodb.create_table(
        TableName="ec_orders",
        KeySchema=[{"AttributeName": "order_id", "KeyType": "HASH"}],
        AttributeDefinitions=[
            {"AttributeName": "order_id", "AttributeType": "S"},
            {"AttributeName": "user_id", "AttributeType": "S"}
        ],
        GlobalSecondaryIndexes=[{
            "IndexName": "user-id-index",
            "KeySchema": [{"AttributeName": "user_id", "KeyType": "HASH"}],
            "Projection": {"ProjectionType": "ALL"},

        }],

    )
    print("✅ ec_orders テーブル作成完了")


def seed_products():
    """サンプル商品データを投入"""
    import uuid
    resource = boto3.resource("dynamodb", region_name=AWS_REGION)
    table = resource.Table("ec_products")

    products = [
        {"product_id": str(uuid.uuid4()), "name": "ワイヤレスイヤホン Pro", "description": "高音質・ノイズキャンセリング搭載の完全ワイヤレスイヤホン。最大30時間再生。", "price": 12800, "image_url": "https://placehold.co/400x400/1a1a2e/ffffff?text=Earphones", "category": "electronics", "stock": 50},
        {"product_id": str(uuid.uuid4()), "name": "メカニカルキーボード", "description": "青軸メカニカルスイッチ採用。RGBバックライト付き。", "price": 8900, "image_url": "https://placehold.co/400x400/16213e/ffffff?text=Keyboard", "category": "electronics", "stock": 30},
        {"product_id": str(uuid.uuid4()), "name": "USBハブ 7ポート", "description": "USB-C接続対応。PD充電ポート付き。アルミ製ボディ。", "price": 3200, "image_url": "https://placehold.co/400x400/0f3460/ffffff?text=USB+Hub", "category": "electronics", "stock": 100},
        {"product_id": str(uuid.uuid4()), "name": "モバイルバッテリー 20000mAh", "description": "大容量20000mAh。急速充電対応。軽量コンパクト設計。", "price": 5600, "image_url": "https://placehold.co/400x400/533483/ffffff?text=Battery", "category": "electronics", "stock": 80},
        {"product_id": str(uuid.uuid4()), "name": "ノートPC スタンド", "description": "アルミ製折りたたみスタンド。高さ6段階調整可能。", "price": 2800, "image_url": "https://placehold.co/400x400/2b2d42/ffffff?text=Stand", "category": "accessories", "stock": 60},
        {"product_id": str(uuid.uuid4()), "name": "ウェブカメラ 4K", "description": "4K対応高画質ウェブカメラ。オートフォーカス・内蔵マイク搭載。", "price": 9800, "image_url": "https://placehold.co/400x400/1b4332/ffffff?text=Webcam", "category": "electronics", "stock": 25},
    ]

    for product in products:
        table.put_item(Item=product)
    print(f"✅ サンプル商品 {len(products)} 件を投入完了")


if __name__ == "__main__":
    import time
    print("DynamoDBテーブルのセットアップを開始します...")
    create_users_table()
    create_products_table()
    create_cart_table()
    create_orders_table()
    print("テーブル作成を待機中...")
    time.sleep(10)
    seed_products()
    print("\n🎉 セットアップ完了！")
