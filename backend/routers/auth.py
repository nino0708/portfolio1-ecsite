import uuid
from fastapi import APIRouter, HTTPException
from boto3.dynamodb.conditions import Key
from database import get_table, USERS_TABLE
from models.schemas import UserRegister, UserLogin, TokenResponse
from utils.auth import hash_password, verify_password, create_access_token

router = APIRouter()


@router.post("/register", response_model=TokenResponse)
def register(user: UserRegister):
    table = get_table(USERS_TABLE)

    # メールアドレス重複チェック
    response = table.query(
        IndexName="email-index",
        KeyConditionExpression=Key("email").eq(user.email)
    )
    if response["Items"]:
        raise HTTPException(status_code=400, detail="このメールアドレスは既に登録されています")

    user_id = str(uuid.uuid4())
    table.put_item(Item={
        "user_id": user_id,
        "email": user.email,
        "name": user.name,
        "password": hash_password(user.password),
        "created_at": str(uuid.uuid1().time)
    })

    token = create_access_token(user_id, user.email)
    return TokenResponse(access_token=token, user_name=user.name)


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin):
    table = get_table(USERS_TABLE)

    response = table.query(
        IndexName="email-index",
        KeyConditionExpression=Key("email").eq(credentials.email)
    )
    if not response["Items"]:
        raise HTTPException(status_code=401, detail="メールアドレスまたはパスワードが間違っています")

    user = response["Items"][0]
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="メールアドレスまたはパスワードが間違っています")

    token = create_access_token(user["user_id"], user["email"])
    return TokenResponse(access_token=token, user_name=user["name"])
