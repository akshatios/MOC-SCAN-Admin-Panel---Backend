from fastapi import Depends, Query
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import subjects_collection
from auth.views.checkToken import checkToken


async def get_subjects(classId: str = Query(..., description="ID of the class to fetch subjects for"), token: str = Depends(checkToken)):
    try:
        if not ObjectId.is_valid(classId):
            return JSONResponse(status_code=400, content={"msg": "Invalid classId", "status": False})

        pipeline = [
            {"$match": {"classId": ObjectId(classId)}},
            {"$project": {"_id": {"$toString": "$_id"}, "name": 1, "code": 1}},
            {"$sort": {"name": 1}}
        ]
        subjects = await subjects_collection.aggregate(pipeline).to_list(length=None)

        if not subjects:
            return JSONResponse(status_code=404, content={"msg": "No subjects found for this class", "status": False})

        return JSONResponse(status_code=200, content={"data": subjects, "status": True})

    except Exception as e:
        return JSONResponse(status_code=500, content={"msg": "Something went wrong", "error": str(e)})
