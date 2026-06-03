from fastapi import APIRouter, HTTPException, status
from core.database import admin_collection
from fastapi import Request, Body
from auth.views.createToken import create_token
import bcrypt

router = APIRouter()

async def admin_login(request: Request, body: dict = Body(
    example= {
        "email": "admin@gmail.com",
        "password": "Admin12345"
    }
)):
    body = await request.json()
    email = body.get("email", "").strip().lower()
    password = body.get("password").strip()

    if not email:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail={"msg": "email is required", "status": False})
    if not password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail={"msg": "password is required", "status": False})

    admin_doc = await admin_collection.find_one({"email": email})
    if not admin_doc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail={"msg": "email not found", "status": False})

    stored_hash = admin_doc["password"].encode("utf-8")
    try:
        if not bcrypt.checkpw(password.encode("utf-8"), stored_hash):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail={"msg": "password is wrong", "status": False})
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail={"msg": "password hash is invalid", "status": False})

    token = create_token(admin_doc)

    return {
        "msg": "logged in",
        "status": True,
        "token": token,
        "email": admin_doc["email"],
        "name": admin_doc["name"],
    }
