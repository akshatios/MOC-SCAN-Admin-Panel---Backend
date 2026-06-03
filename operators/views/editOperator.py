from fastapi import Depends, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
from bson import ObjectId
from datetime import datetime
import bcrypt
from core.database import operators_collection
from auth.views.checkToken import checkToken


class EditOperatorRequest(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    assignedadmin: Optional[str] = None


async def edit_operator(id: str, payload: EditOperatorRequest, token: str = Depends(checkToken)):
    if not ObjectId.is_valid(id):
        return JSONResponse(status_code=400, content={"msg": "Invalid operator ID"})

    operator = await operators_collection.find_one({"_id": ObjectId(id)})
    if not operator:
        return JSONResponse(status_code=404, content={"msg": "Operator not found"})

    update_data = {}

    if payload.name and payload.name.strip():
        update_data["name"] = payload.name.strip()

    if payload.email and payload.email.strip():
        return JSONResponse(status_code=400, content={"msg": "Email cannot be changed"})

    if payload.assignedadmin and payload.assignedadmin.strip():
        update_data["assignedadmin"] = payload.assignedadmin.strip()

    if payload.password and payload.password.strip():
        if len(payload.password.strip()) < 6:
            return JSONResponse(status_code=400, content={"msg": "Password must be at least 6 characters"})
        update_data["password"] = bcrypt.hashpw(payload.password.strip().encode(), bcrypt.gensalt()).decode()

    if not update_data:
        return JSONResponse(status_code=200, content={"msg": "No changes provided", "status": True})

    update_data["updatedAt"] = datetime.now()

    try:
        result = await operators_collection.update_one({"_id": ObjectId(id)}, {"$set": update_data})
        if result.modified_count == 0:
            return JSONResponse(status_code=200, content={"msg": "No changes applied", "status": True})
        return JSONResponse(status_code=200, content={"msg": "Operator updated successfully", "status": True})
    except Exception as e:
        raise HTTPException(status_code=500, detail={"msg": "Something went wrong", "error": str(e)})
