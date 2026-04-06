import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from database import get_table, CART_TABLE, PRODUCTS_TABLE, ORDERS_TABLE
from models.schemas import OrderCreate, OrderResponse
from utils.auth import get_current_user
from boto3.dynamodb.conditions import Key

router = APIRouter()


@router.post("/", response_model=OrderResponse)
def create_order(order_data: OrderCreate, current_user: dict = Depends(get_current_user)):
    cart_table = get_table(CART_TABLE)
    products_table = get_table(PRODUCTS_TABLE)
    orders_table = get_table(ORDERS_TABLE)

    # カートの中身を取得
    cart_response = cart_table.query(
        KeyConditionExpression=Key("user_id").eq(current_user["user_id"])
    )
    cart_items = cart_response["Items"]

    if not cart_items:
        raise HTTPException(status_code=400, detail="カートが空です")

    # 注文アイテムを組み立て
    order_items = []
    total_price = 0.0

    for cart_item in cart_items:
        product = products_table.get_item(
            Key={"product_id": cart_item["product_id"]}
        ).get("Item")
        if product:
            quantity = int(cart_item["quantity"])
            price = float(product["price"])
            order_items.append({
                "product_id": cart_item["product_id"],
                "name": product["name"],
                "price": price,
                "quantity": quantity
            })
            total_price += price * quantity

    order_id = str(uuid.uuid4())
    created_at = datetime.utcnow().isoformat()

    order = {
        "order_id": order_id,
        "user_id": current_user["user_id"],
        "items": order_items,
        "total_price": round(total_price, 2),
        "shipping_name": order_data.shipping_name,
        "shipping_address": order_data.shipping_address,
        "shipping_phone": order_data.shipping_phone,
        "status": "confirmed",
        "created_at": created_at
    }

    orders_table.put_item(Item=order)

    # カートを空にする
    for cart_item in cart_items:
        cart_table.delete_item(Key={
            "user_id": current_user["user_id"],
            "product_id": cart_item["product_id"]
        })

    return OrderResponse(**order)


@router.get("/", response_model=list[OrderResponse])
def get_orders(current_user: dict = Depends(get_current_user)):
    orders_table = get_table(ORDERS_TABLE)
    response = orders_table.query(
        IndexName="user-id-index",
        KeyConditionExpression=Key("user_id").eq(current_user["user_id"])
    )
    return response["Items"]


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: str, current_user: dict = Depends(get_current_user)):
    orders_table = get_table(ORDERS_TABLE)
    response = orders_table.get_item(Key={"order_id": order_id})
    order = response.get("Item")
    if not order or order["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=404, detail="注文が見つかりません")
    return order
