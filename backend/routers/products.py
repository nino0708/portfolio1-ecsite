from fastapi import APIRouter, HTTPException
from database import get_table, PRODUCTS_TABLE
from models.schemas import Product

router = APIRouter()


@router.get("/", response_model=list[Product])
def get_products(category: str = None):
    table = get_table(PRODUCTS_TABLE)

    if category:
        from boto3.dynamodb.conditions import Key
        response = table.query(
            IndexName="category-index",
            KeyConditionExpression=Key("category").eq(category)
        )
    else:
        response = table.scan()

    return response["Items"]


@router.get("/{product_id}", response_model=Product)
def get_product(product_id: str):
    table = get_table(PRODUCTS_TABLE)
    response = table.get_item(Key={"product_id": product_id})
    item = response.get("Item")
    if not item:
        raise HTTPException(status_code=404, detail="商品が見つかりません")
    return item
