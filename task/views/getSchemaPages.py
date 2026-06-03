from fastapi import Depends, Query
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import courses_schemas_relation_collection
from auth.views.checkToken import checkToken


async def get_schema_pages(subjectId: str = Query(..., description="ID of the subject to fetch schema pages for"), token: str = Depends(checkToken)):
    try:
        if not ObjectId.is_valid(subjectId):
            return JSONResponse(status_code=400, content={"msg": "Invalid subjectId", "status": False})

        pipeline = [
            {"$match": {"subjectId": ObjectId(subjectId)}},
            {
                "$lookup": {
                    "from": "schemas",
                    "localField": "schemaId",
                    "foreignField": "_id",
                    "as": "schemaInfo"
                }
            },
            {"$unwind": "$schemaInfo"},
            {
                "$project": {
                    "_id": 0,
                    "schemaId": {"$toString": "$schemaId"},
                    "numberOfPage": "$schemaInfo.numberOfPage"
                }
            }
        ]

        result = await courses_schemas_relation_collection.aggregate(pipeline).to_list(length=1)

        if not result:
            return JSONResponse(status_code=404, content={"msg": "No schema found for this subject", "status": False})

        return JSONResponse(status_code=200, content={"data": result[0], "status": True})

    except Exception as e:
        return JSONResponse(status_code=500, content={"msg": "Something went wrong", "error": str(e)})
