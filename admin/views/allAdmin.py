from typing import List, Tuple, Set
from fastapi import Request, Depends, Query
from bson import ObjectId
from fastapi.responses import JSONResponse
from core.database import admin_collection
from auth.views.checkToken import checkToken

# Permission labels mapping (label, set_of_methods)
PERMISSION_LABELS: List[Tuple[str, Set[str]]] = [
    ("All", {"GET", "POST", "PUT", "DELETE"}),
    ("Read & Edit", {"GET", "POST", "PUT"}),  
    ("Read & Delete", {"GET", "DELETE"}),     
    ("Write", {"POST", "PUT"}),                
    ("Delete", {"DELETE"}),
    ("Read", {"GET"}),
]

def map_methods_to_labels(methods: List[str]) -> Tuple[List[str], bool]:
    normalized = {m.upper() for m in (methods or []) if isinstance(m, str)}
    has_options = "OPTIONS" in normalized
    normalized.discard("OPTIONS")

    if not normalized:
        return ([], has_options)

    labels: List[str] = []
    remaining = set(normalized)

    for label, mset in PERMISSION_LABELS:
        if mset.issubset(remaining):
            labels.append(label)
            remaining -= mset

    if remaining:
        if "GET" in remaining:
            labels.append("Read")
            remaining.discard("GET")
        if "POST" in remaining or "PUT" in remaining:
            labels.append("Write")
            remaining.discard("POST")
            remaining.discard("PUT")
        if "DELETE" in remaining:
            labels.append("Delete")
            remaining.discard("DELETE")

    return (labels, has_options)

async def all_admin(
    request: Request,
    start: int = Query(0),
    limit: int = Query(10),
    searched: str = Query(""),
    sort_by: str = Query(None),
    token: str = Depends(checkToken)
):
    try:
        user_id = getattr(request.state, "userId", None)
        if not user_id:
            return JSONResponse(status_code=401, content={"err": "Unauthorized"})

        admin = await admin_collection.find_one({"_id": ObjectId(user_id)})
        if not admin:
            return JSONResponse(status_code=403, content={"err": "Forbidden"})

        filter_query = {}
        if isinstance(searched, str) and searched.strip():
            filter_query = {
                "$or": [
                    {"name": {"$regex": searched, "$options": "i"}},
                    {"email": {"$regex": searched, "$options": "i"}},
                ]
            }

        role = getattr(request.state, "role", None)

        if str(role or "").lower() == "superadmin":
            filter_query["role"] = {"$not": {"$regex": "^superadmin$", "$options": "i"}}
        elif str(role or "").lower() == "admin":
            filter_query["_id"] = ObjectId(user_id)
        else:
            return JSONResponse(status_code=403, content={"err": "Forbidden"})

        total_admin_count = await admin_collection.count_documents(filter_query)
        response_cursor = admin_collection.find(filter_query, {"password": 0}).skip(start * limit).limit(limit)
        response = await response_cursor.to_list(length=limit)

        for admin_doc in response:
            admin_doc["_id"] = str(admin_doc["_id"])

            stored_perms = admin_doc.get("permissions", []) or []

            friendly_labels, has_options = map_methods_to_labels(stored_perms)

            admin_doc["permissions"] = friendly_labels

        return JSONResponse(status_code=200, content={
            "AdminList": response,
            "start": start,
            "limit": limit,
            "totalData": total_admin_count,
            "totalPages": (total_admin_count + limit - 1) // limit
        })

    except Exception as error:
        return JSONResponse(status_code=400, content={"err": str(error)})
