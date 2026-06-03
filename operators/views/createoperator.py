from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel
from core.database import operators_collection
from auth.views.checkToken import checkToken
from datetime import datetime
import bcrypt
import bson
import re

def is_valid_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

EMAIL_REGEX = re.compile(
    r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$'
)
def is_valid_email(email: str) -> bool:
    return bool(EMAIL_REGEX.match(email))

class CreateoperatorWithTasksRequest(BaseModel):
    name: str
    email: str
    password: str
    assignedadmin: str

async def create_operator(
    request: Request,
    payload: CreateoperatorWithTasksRequest,
    token: str = Depends(checkToken), 
):
    # clean data
    name = payload.name.strip()
    email = payload.email.strip().lower()
    password = payload.password.strip()
    assignedadmin = payload.assignedadmin.strip()
    # validations
    if not name:
        raise HTTPException(status_code=400, detail={"msg": "please add name field"})
    if not is_valid_email(email):
        raise HTTPException(status_code=422, detail={"msg": "Invalid email address"})

    if not email:
        raise HTTPException(status_code=400, detail={"msg": "Email is required"})
    if email != None and isinstance(email, str):
        email = email.strip().lower()
    else:
        raise HTTPException(status_code=400, detail={"msg": "Invalid email format"})
    if not is_valid_email(email):
        raise HTTPException(status_code=400, detail={"msg": "Invalid email format"})

    if not password:
        raise HTTPException(status_code=400, detail={"msg": "please add password field"})
    if len(password) < 6:
        raise HTTPException(status_code=400, detail={"msg": "password must be at least 6 characters"})
    
    if not assignedadmin:
        raise HTTPException(status_code=400, detail={"msg": "please add assignedadmin field"})


    try:
        existing_operator = await operators_collection.find_one({"email": email})
        if existing_operator:
            raise HTTPException(
                status_code=400,
                detail={"msg": "operator with this email already exists"}
            )

        now = datetime.now()

        operator_data = {
            "name": name,
            "email": email,
            "password": bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode(),
            "assignedadmin": assignedadmin,
            "createdBy": bson.ObjectId(request.state.userId),
            "tasks": [],
            "createdAt": now,
            "updatedAt": now
        }

        operator_result = await operators_collection.insert_one(operator_data)

        return {
            "msg": "operator created successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={"msg": f"internal server error: {str(e)}"}
        )