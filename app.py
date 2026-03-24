from fastapi import FastAPI, HTTPException, Response, Request, Cookie, Header
from pydantic import BaseModel
from typing import Optional, List, Annotated
from datetime import datetime, timezone

from models import UserCreate, CommonHeaders
from auth import generate_user_id, create_session_token, verify_session_token

app = FastAPI(title="КР 2 - FastAPI")

@app.post("/create_user", response_model=UserCreate)
def create_user(user: UserCreate):
    return user

sample_products = [
    {"product_id": 123, "name": "Smartphone", "category": "Electronics", "price": 599.99},
    {"product_id": 456, "name": "Phone Case", "category": "Accessories", "price": 19.99},
    {"product_id": 789, "name": "Iphone", "category": "Electronics", "price": 1299.99},
    {"product_id": 101, "name": "Headphones", "category": "Accessories", "price": 99.99},
    {"product_id": 202, "name": "Smartwatch", "category": "Electronics", "price": 299.99}
]

@app.get("/products/search")
def search_products(keyword: str, category: Optional[str] = None, limit: int = 10):
    results = []
    for p in sample_products:
        if keyword.lower() in p["name"].lower():
            if category and p["category"].lower() != category.lower():
                continue
            results.append(p)
            
    return results[:limit]

@app.get("/product/{product_id}")
def get_product(product_id: int):
    for p in sample_products:
        if p["product_id"] == product_id:
            return p
    raise HTTPException(status_code=404, detail="Product not found")


class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(data: LoginData, response: Response):
    if data.username != "user123" or data.password != "password123":
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_id = generate_user_id()
    token = create_session_token(user_id)

    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        secure=False, 
        max_age=300 
    )
    return {"message": "Login successful"}

@app.get("/profile")
def get_profile(response: Response, session_token: Optional[str] = Cookie(None)):
    if not session_token:
        response.status_code = 401
        return {"message": "Unauthorized"}

    user_id, should_update = verify_session_token(session_token)

    if not user_id:
        response.status_code = 401
        return {"message": "Session expired or invalid"}

    if should_update:
        new_token = create_session_token(user_id)
        response.set_cookie(
            key="session_token",
            value=new_token,
            httponly=True,
            secure=False,
            max_age=300
        )


    return {
        "user_id": user_id,
        "username": "user123", 
        "session_updated": should_update
    }

@app.get("/headers")
def get_headers(headers: Annotated[CommonHeaders, Header()]):

    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language
    }

@app.get("/info")
def get_info(headers: Annotated[CommonHeaders, Header()], response: Response):

    response.headers["X-Server-Time"] = datetime.now(timezone.utc).isoformat()
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        }
    }