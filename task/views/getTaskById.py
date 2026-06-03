from fastapi import Depends
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import task_collection
from helping_function.serilization import serialize_document
from auth.views.checkToken import checkToken


async def get_task_by_id(task_id: str, token: str = Depends(checkToken)):
    if not ObjectId.is_valid(task_id):
        return JSONResponse(status_code=400, content={"msg": "Invalid task ID"})

    pipeline = [
        {"$match": {"_id": ObjectId(task_id)}},
        {
            "$lookup": {
                "from": "operators",
                "localField": "operator_id",
                "foreignField": "_id",
                "as": "operatorInfo"
            }
        },
        {
            "$addFields": {
                "operator": {"$arrayElemAt": ["$operatorInfo.name", 0]}
            }
        },
        {"$unset": ["operator_id", "operatorInfo"]}
    ]

    result = await task_collection.aggregate(pipeline).to_list(length=1)
    if not result:
        return JSONResponse(status_code=404, content={"msg": "Task not found"})

    task = await serialize_document(result[0])
    return JSONResponse(status_code=200, content={"data": task, "status": True})
