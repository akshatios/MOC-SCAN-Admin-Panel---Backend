from fastapi import HTTPException, Depends
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import task_collection, operators_collection
from auth.views.checkToken import checkToken


async def delete_task(task_id: str, token: str = Depends(checkToken)):
    if not ObjectId.is_valid(task_id):
        return JSONResponse(status_code=400, content={"msg": "Invalid task ID"})

    task = await task_collection.find_one({"_id": ObjectId(task_id)})
    if not task:
        return JSONResponse(status_code=404, content={"msg": "Task not found"})

    try:
        await task_collection.delete_one({"_id": ObjectId(task_id)})

        await operators_collection.update_one(
            {"_id": task.get("operator_id")},
            {"$pull": {"tasks": ObjectId(task_id)}}
        )

        return JSONResponse(status_code=200, content={"msg": "Task deleted successfully", "status": True})
    except Exception as e:
        raise HTTPException(status_code=500, detail={"msg": "Something went wrong", "error": str(e)})
