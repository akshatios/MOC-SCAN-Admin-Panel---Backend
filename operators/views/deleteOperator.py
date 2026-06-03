from fastapi import Depends
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import operators_collection
from auth.views.checkToken import checkToken


async def delete_operator(id: str, token: str = Depends(checkToken)):
    if not ObjectId.is_valid(id):
        return JSONResponse(status_code=400, content={"msg": "Invalid operator ID"})

    operator = await operators_collection.find_one({"_id": ObjectId(id)})
    if not operator:
        return JSONResponse(status_code=404, content={"msg": "Operator not found"})

    await operators_collection.delete_one({"_id": ObjectId(id)})
    return JSONResponse(status_code=200, content={"msg": "Operator deleted successfully", "status": True})
