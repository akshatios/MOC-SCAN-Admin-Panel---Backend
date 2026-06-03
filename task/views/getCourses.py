from fastapi import Depends
from fastapi.responses import JSONResponse
from core.database import courses_collection
from auth.views.checkToken import checkToken


async def get_courses(token: str = Depends(checkToken)):
    try:
        pipeline = [
            {
                "$project": {
                    "_id": {"$toString": "$_id"},
                    "classCode": 1,
                    "year": 1,
                    "className": {
                        "$concat": [
                            "$className",
                            " - ",
                            {"$toString": "$year"}
                        ]
                    }
                }
            },
            {"$sort": {"className": 1}}
        ]
        courses = await courses_collection.aggregate(pipeline).to_list(length=None)

        if not courses:
            return JSONResponse(status_code=404, content={"msg": "No courses found", "status": False})

        return JSONResponse(status_code=200, content={"data": courses, "status": True})

    except Exception as e:
        return JSONResponse(status_code=500, content={"msg": "Something went wrong", "error": str(e)})
