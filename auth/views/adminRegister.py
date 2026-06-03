from fastapi import APIRouter, Request, HTTPException, Body
from core.database import admin_collection
import bcrypt

router = APIRouter()

PERMISSION_MAP = {
    "all": ["GET", "POST", "PUT", "DELETE"],
    "read": ["GET"],
    "write": ["POST", "PUT"],
    "delete": ["DELETE"],
    "read & edit": ["GET", "POST", "PUT"],
    "read & delete": ["GET", "DELETE"],
}

async def register_admin(request: Request, body: dict = Body(
    example={
        "name": "admin",
        "email": "example@gmail.com",
        "password": "Admin12345",
        "role": "admin",
        "permissions": ["all", "read", "write", "delete", "read & edit", "read & delete"]
    }
)):
    body = await request.json()

    # safe extraction
    name = (body.get("name") or "").strip().lower()
    email = (body.get("email") or "").strip().lower()
    password = (body.get("password") or "").strip()
    # normalize role to lowercase for comparisons and storage
    role = (body.get("role") or "admin").strip()
    role_lower = role.lower()
    permissions = body.get("permissions", [])

    if isinstance(permissions, str):
        permissions = [permissions]

    final_permissions = set()
    for perm in permissions:
        perm_lower = (perm or "").lower()
        if perm_lower in PERMISSION_MAP:
            final_permissions.update(PERMISSION_MAP[perm_lower])
    if not final_permissions:
        final_permissions = set(PERMISSION_MAP["all"])
    final_permissions.add("OPTIONS")

    if not name:
        raise HTTPException(status_code=400, detail={"msg": "please add name field"})
    if not email:
        raise HTTPException(status_code=400, detail={"msg": "please add email field"})
    if not password:
        raise HTTPException(status_code=400, detail={"msg": "please add password field"})
    if not role:
        raise HTTPException(status_code=400, detail={"msg": "please add role field"})
    if not permissions:
        raise HTTPException(status_code=400, detail={"msg": "please add permissions field"})

    try:
        # unique email check
        check_unique_email = await admin_collection.find_one({"email": email})
        if check_unique_email:
            raise HTTPException(status_code=400, detail={"msg": "Email already registered...", "status": False})
        role_to_store = role.capitalize()
        # insert (store role as lowercase for consistency going forward)
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        admin_signup_response = await admin_collection.insert_one({
            "name": name,
            "email": email,
            "password": hashed_password,
            "role": role_to_store,
            "permissions": list(final_permissions),
            "status": "success"
        })

        if not getattr(admin_signup_response, "inserted_id", None):
            raise HTTPException(status_code=400, detail={"msg": "not signed up", "status": False})

        return {"msg": "Registered successfully", "status": True}

    except HTTPException:
        # allow intentional HTTP errors to be returned unchanged
        raise
    except Exception as error:
        # unexpected errors
        raise HTTPException(status_code=500, detail={
            "msg": "something went wrong....",
            "err": str(error)
        })
