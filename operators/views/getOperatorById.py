from fastapi import Depends
from fastapi.responses import JSONResponse
from bson import ObjectId
from core.database import operators_collection
from helping_function.serilization import serialize_document
from auth.views.checkToken import checkToken


async def get_operator_by_id(id: str, token: str = Depends(checkToken)):
    if not ObjectId.is_valid(id):
        return JSONResponse(status_code=400, content={"msg": "Invalid operator ID"})

    operator = await operators_collection.find_one(
        {"_id": ObjectId(id)},
        {"password": 0}
    )

    if not operator:
        return JSONResponse(status_code=404, content={"msg": "Operator not found"})

    operator = await serialize_document(operator)
    return JSONResponse(status_code=200, content={"data": operator, "status": True})
