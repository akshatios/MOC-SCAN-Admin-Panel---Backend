from fastapi import Request, HTTPException, Depends
from typing import List, Tuple, Set
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import admin_collection
from auth.views.checkToken import checkToken

PERMISSION_LABELS: List[Tuple[str, Set[str]]] = [
    # ("All", {"GET", "POST", "PUT", "DELETE"}),
    ("Read & Edit", {"POST", "PUT"}),
    ("Read", {"GET"}),
    ("Read & Delete", {"DELETE"}),                     
    # ("Delete", {"DELETE"}),
    
]

def map_methods_to_labels(methods: List[str]) -> Tuple[List[str], bool]:
    normalized = {m.upper() for m in (methods or []) if isinstance(m, str)}
    has_options = "OPTIONS" in normalized
    normalized.discard("OPTIONS")

    labels: List[str] = []

    # Add all labels that match any of the permission methods
    for label, mset in PERMISSION_LABELS:
        if mset & normalized:  # intersection check
            labels.append(label)

    return (labels, has_options)

async def getadminid(request: Request, id: str, token: str = Depends(checkToken)):
    try:
        if not token:
            return JSONResponse(status_code=401, content={"msg": "Token is required"})

        if not ObjectId.is_valid(id):
            return JSONResponse(status_code=400, content={"msg": "Invalid admin ID"})

        # Exclude password from projection
        admin = await admin_collection.find_one({"_id": ObjectId(id)}, {"password": 0})
        if not admin:
            return JSONResponse(status_code=404, content={"msg": "Admin not found"})

        # Convert stored permission methods to friendly labels (same logic as all_admin)
        stored_perms = admin.get("permissions", []) or []
        friendly_labels, has_options = map_methods_to_labels(stored_perms)

        admin["permissions"] = friendly_labels
        admin["hasOptions"] = has_options  # optional: includes whether OPTIONS was present
        admin["_id"] = str(admin["_id"])

        return JSONResponse(content=admin, status_code=200)

    except Exception as e:
        return JSONResponse(
            content={"msg": "Something went wrong", "error": str(e)},
            status_code=500
        )
