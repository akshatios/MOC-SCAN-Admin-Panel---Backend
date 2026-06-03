from fastapi import Depends, Request
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import task_collection, operators_collection, admin_collection, document_collection
from helping_function.serilization import serialize_document
from auth.views.checkToken import checkToken


async def get_booklet_data(request: Request, page: int = 1, limit: int = 10, token: str = Depends(checkToken)):
    page = max(1, page)
    limit = max(1, min(limit, 100))
    skip = (page - 1) * limit

    role = str(getattr(request.state, "role", "") or "").lower()
    user_id = getattr(request.state, "userId", None)

    match_stage = {}
    if role == "admin":
        admin = await admin_collection.find_one({"_id": ObjectId(user_id)}, {"name": 1})
        admin_name = admin.get("name", "") if admin else ""
        admin_operators = await operators_collection.find(
            {
                "$or": [
                    {"createdBy": ObjectId(user_id)},
                    {"assignedadmin": admin_name}
                ]
            },
            {"_id": 1}
        ).to_list(length=None)
        operator_ids = [op["_id"] for op in admin_operators]
        match_stage = {"operator_id": {"$in": operator_ids}}
    elif role != "superadmin":
        return JSONResponse(status_code=403, content={"msg": "Forbidden"})

    total = await task_collection.count_documents(match_stage)

    pipeline = [
        {"$match": match_stage},
        {"$skip": skip},
        {"$limit": limit},
        # join operator from operators collection
        {
            "$lookup": {
                "from": "operators",
                "localField": "operator_id",
                "foreignField": "_id",
                "as": "operatorInfo"
            }
        },
        # join admin from admins collection using assignedadmin field in operator
        {
            "$lookup": {
                "from": "admins",
                "let": {"adminName": {"$arrayElemAt": ["$operatorInfo.assignedadmin", 0]}},
                "pipeline": [
                    {
                        "$match": {
                            "$expr": {
                                "$eq": ["$name", "$$adminName"]
                            }
                        }
                    }
                ],
                "as": "adminInfo"
            }
        },
        # join document collection using task _id
        {
            "$lookup": {
                "from": "document",
                "localField": "_id",
                "foreignField": "taskId",
                "as": "documentInfo"
            }
        },
        {
            "$project": {
                "bookletCode": 1,
                "taskName": 1,
                "description": 1,
                "page": 1,
                "formate": 1,
                "save": 1,
                "type": 1,
                "deadline": 1,
                "status": 1,
                "createdAt": 1,
                "updatedAt": 1,
                "operator": {"$arrayElemAt": ["$operatorInfo.name", 0]},
                "admin": {"$arrayElemAt": ["$adminInfo.name", 0]},
                "fileUrl": {"$arrayElemAt": ["$documentInfo.fileUrl", 0]}
            }
        }
    ]

    tasks = await task_collection.aggregate(pipeline).to_list(length=limit)
    tasks = await serialize_document(tasks)

    return JSONResponse(status_code=200, content={
        "data": tasks,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "totalPages": -(-total // limit)
        },
        "status": True
    })
