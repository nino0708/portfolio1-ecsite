from fastapi import APIRouter, Depends, HTTPException
from database import get_table, CART_TABLE, PRODUCTS_TABLE
from models.schemas import CartItem, CartItemResponse
from utils.auth import get_current_user

router = APIRouter()


@router.get("/", response_model=list[CartItemResponse])
def get_cart(current_user: dict = Depends(get_current_user)):
    cart_table = get_table(CART_TABLE)
    products_table = get_table(PRODUCTS_TABLE)

    from boto3.dynamodb.conditions import Key
    response = cart_table.query(
        KeyConditionExpression=Key("user_id").eq(current_user["user_id"])
    )

    cart_items = []
    for item in response["Items"]:
        product = products_table.get_item(
            Key={"product_id": item["product_id"]}
        ).get("Item")
        if product:
            cart_items.append(CartItemResponse(
                product_id=item["product_id"],
                name=product["name"],
                price=float(product["price"]),
                image_url=product["image_url"],
                quantity=int(item["quantity"])
            ))
    return cart_items


@router.post("/")
def add_to_cart(item: CartItem, current_user: dict = Depends(get_current_user)):
    cart_table = get_table(CART_TABLE)

    # 既にカートにある場合は数量を更新
    existing = cart_table.get_item(Key={
        "user_id": current_user["user_id"],
        "product_id": item.product_id
    }).get("Item")

    if existing:
        cart_table.update_item(
            Key={"user_id": current_user["user_id"], "product_id": item.product_id},
            UpdateExpression="SET quantity = quantity + :q",
            ExpressionAttributeValues={":q": item.quantity}
        )
    else:
        cart_table.put_item(Item={
            "user_id": current_user["user_id"],
            "product_id": item.product_id,
            "quantity": item.quantity
        })
    return {"message": "カートに追加しました"}


@router.put("/{product_id}")
def update_cart(product_id: str, item: CartItem, current_user: dict = Depends(get_current_user)):
    cart_table = get_table(CART_TABLE)

    if item.quantity <= 0:
        cart_table.delete_item(Key={
            "user_id": current_user["user_id"],
            "product_id": product_id
        })
        return {"message": "カートから削除しました"}

    cart_table.update_item(
        Key={"user_id": current_user["user_id"], "product_id": product_id},
        UpdateExpression="SET quantity = :q",
        ExpressionAttributeValues={":q": item.quantity}
    )
    return {"message": "数量を更新しました"}


@router.delete("/{product_id}")
def remove_from_cart(product_id: str, current_user: dict = Depends(get_current_user)):
    cart_table = get_table(CART_TABLE)
    cart_table.delete_item(Key={
        "user_id": current_user["user_id"],
        "product_id": product_id
    })
    return {"message": "カートから削除しました"}
