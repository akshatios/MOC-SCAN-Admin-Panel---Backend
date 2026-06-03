from fastapi import APIRouter, HTTPException, Depends, Body
from fastapi.responses import JSONResponse
from typing import List, Optional
from pydantic import BaseModel, Field
from bson import ObjectId
import bcrypt

from core.database import admin_collection
from auth.views.checkToken import checkToken

router = APIRouter()

# Map friendly permissions to HTTP methods
PERMISSION_MAP = {
    "all": ["GET", "POST", "PUT", "DELETE"],
    "read": ["GET"],
    "write": ["POST", "PUT"],
    "delete": ["DELETE"],
    "read & edit": ["GET", "POST", "PUT"],
    "read & delete": ["GET", "DELETE"],
}

def map_permissions(permissions_input: List[str]) -> List[str]:
    final_permissions = set()
    for perm in permissions_input or []:
        perm_lower = perm.lower()
        if perm_lower in PERMISSION_MAP:
            final_permissions.update(PERMISSION_MAP[perm_lower])
    if final_permissions:
        final_permissions.add("OPTIONS")
    return list(final_permissions)

class AdminEdit(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    role: Optional[str] = Field(None)
    permissions: Optional[List[str]] = Field(None, description="Frontend-friendly permission names")
    password: Optional[str] = Field(None)

async def edit_admin(
    id: str,
    update: AdminEdit,
    token: str = Depends(checkToken)
):
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail={"msg": "Invalid admin ID"})

    existing = await admin_collection.find_one({"_id": ObjectId(id)})
    if not existing:
        raise HTTPException(status_code=404, detail={"msg": "Admin not found"})

    update_data = {}

    # Update name if provided
    if update.name:
        update_data["name"] = update.name.strip().lower()

    # Update role if provided
    if update.role:
        update_data["role"] = update.role.strip()

    # Update permissions if provided
    if update.permissions:
        update_data["permissions"] = map_permissions(update.permissions)
        
    if update.password and update.password.strip():
        password = update.password.strip()
        if len(password) < 6:
            return JSONResponse(status_code=400, content={"msg": "Password must be at least 6 characters"})
        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        update_data["password"] = hashed_password
        
    if not update_data:
        return JSONResponse(status_code=200, content={"msg": "No changes provided", "status": True})

    try:
        result = await admin_collection.update_one({"_id": ObjectId(id)}, {"$set": update_data})
        if result.modified_count == 0:
            return JSONResponse(status_code=200, content={"msg": "No changes applied", "status": True})

        return JSONResponse(status_code=200, content={"msg": "Admin updated successfully", "status": True})

    except Exception as error:
        raise HTTPException(status_code=500, detail={"msg": "Something went wrong", "err": str(error), "status": False})
