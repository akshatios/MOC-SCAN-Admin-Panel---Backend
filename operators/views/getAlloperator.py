from fastapi import Request, Depends
from fastapi.responses import JSONResponse
from core.database import operators_collection, admin_collection
from helping_function.serilization import serialize_document
from auth.views.checkToken import checkToken
from bson import ObjectId


async def get_all_operators(
    request: Request,
    page: int = 1,
    limit: int = 10,
    token: str = Depends(checkToken)
):
    try:
        user_id = getattr(request.state, "userId", None)
        if not user_id:
            return JSONResponse(status_code=401, content={"err": "Unauthorized"})

        page = max(1, page)
        limit = max(1, min(limit, 100))
        skip = (page - 1) * limit

        role = getattr(request.state, "role", None)
        role_lower = str(role or "").lower()

        match_stage = {}
        if role_lower == "admin":
            admin = await admin_collection.find_one({"_id": ObjectId(user_id)}, {"name": 1})
            admin_name = admin.get("name", "") if admin else ""
            match_stage = {
                "$or": [
                    {"createdBy": ObjectId(user_id)},
                    {"assignedadmin": admin_name}
                ]
            }
        elif role_lower != "superadmin":
            return JSONResponse(status_code=403, content={"err": "Forbidden"})

        total = await operators_collection.count_documents(match_stage)

        pipeline = [
            {"$match": match_stage},
            {"$skip": skip},
            {"$limit": limit},
            {
                "$addFields": {
                    "createdByObjectId": {"$toObjectId": "$createdBy"}
                }
            },
            {
                "$lookup": {
                    "from": "admins",
                    "localField": "createdByObjectId",
                    "foreignField": "_id",
                    "as": "createdByInfo"
                }
            },
            {
                "$project": {
                    "name": 1,
                    "email": 1,
                    "assignedadmin": 1,
                    "createdAt": 1,
                    "updatedAt": 1,
                    "createdBy": {"$arrayElemAt": ["$createdByInfo.name", 0]},
                    "taskCount": {
                        "$size": {"$ifNull": ["$tasks", []]}
                    }
                }
            }
        ]

        operators = await operators_collection.aggregate(pipeline).to_list(length=limit)
        operators = await serialize_document(operators)

        return JSONResponse(
            status_code=200,
            content={
                "data": operators,
                "pagination": {
                    "total": total,
                    "page": page,
                    "limit": limit,
                    "totalPages": -(-total // limit)
                }
            }
        )

    except Exception as e:
        return JSONResponse(status_code=500, content={"err": str(e)})