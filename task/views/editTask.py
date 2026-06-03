from fastapi import HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, Literal
from bson import ObjectId
from datetime import datetime
from core.database import task_collection
from auth.views.checkToken import checkToken


class EditTaskRequest(BaseModel):
    description: Optional[str] = None
    noOfbooklet: Optional[int] = None
    formate: Optional[Literal["pdf", "jpg", "png", "bmp", "tiff", "multi-tiff"]] = None
    save: Optional[Literal["local", "cloud"]] = None
    task_type: Optional[Literal["single_page", "double_page"]] = Field(None, alias="type")
    booklet_code: Optional[str] = Field(None, alias="booklet_code")
    task_name: Optional[str] = Field(None, alias="task_name")
    deadline: Optional[datetime] = None
    resolution: Optional[str] = None
    dpi : Optional[int] = None
    crop: Optional[bool] = None
    deskew: Optional[bool] = None
    color_mode: Optional[str] = None
    bit_size : Optional[str] = None
    classCode: Optional[str] = None
    subjectCode: Optional[str] = None
    noOfPages: Optional[str] = None



async def edit_task(task_id: str, payload: EditTaskRequest, token: str = Depends(checkToken)):
    if not ObjectId.is_valid(task_id):
        return JSONResponse(status_code=400, content={"msg": "Invalid task ID"})

    task = await task_collection.find_one({"_id": ObjectId(task_id)})
    if not task:
        return JSONResponse(status_code=404, content={"msg": "Task not found"})

    if payload.classCode is not None:
        return JSONResponse(status_code=400, content={"msg": "classCode cannot be changed"})
    if payload.subjectCode is not None:
        return JSONResponse(status_code=400, content={"msg": "subjectCode cannot be changed"})
    if payload.noOfPages is not None:
        return JSONResponse(status_code=400, content={"msg": "noOfPages cannot be changed"})

    update_data = {}

    if payload.description is not None:
        if not payload.description.strip():
            return JSONResponse(status_code=400, content={"msg": "Description cannot be empty"})
        update_data["description"] = payload.description.strip()

    if payload.noOfbooklet is not None:
        if payload.noOfbooklet <= 0:
            return JSONResponse(status_code=400, content={"msg": "Number of booklets must be a positive integer"})
        update_data["noOfbooklet"] = payload.noOfbooklet

    if payload.formate is not None:
        update_data["formate"] = payload.formate

    if payload.save is not None:
        update_data["save"] = payload.save

    if payload.task_type is not None:
        update_data["type"] = payload.task_type

    if payload.booklet_code is not None:
        if not payload.booklet_code.strip():
            return JSONResponse(status_code=400, content={"msg": "Booklet code cannot be empty"})
        update_data["bookletCode"] = payload.booklet_code.strip()

    if payload.task_name is not None:
        if not payload.task_name.strip():
            return JSONResponse(status_code=400, content={"msg": "Task name cannot be empty"})
        update_data["taskName"] = payload.task_name.strip()

    if payload.deadline is not None:
        update_data["deadline"] = payload.deadline

    if not update_data:
        return JSONResponse(status_code=200, content={"msg": "No changes provided", "status": True})
    
    if payload.resolution is not None:
        update_data["resolution"] = payload.resolution

    if payload.dpi is not None:
        update_data["dpi"] = payload.dpi

    if payload.crop is not None:
        update_data["crop"] = payload.crop

    if payload.deskew is not None:
        update_data["deskew"] = payload.deskew

    if payload.color_mode is not None:
        update_data["colorMode"] = payload.color_mode

    if payload.bit_size is not None:
        update_data["bitSize"] = payload.bit_size

    update_data["updatedAt"] = datetime.now()

    try:
        result = await task_collection.update_one({"_id": ObjectId(task_id)}, {"$set": update_data})
        if result.modified_count == 0:
            return JSONResponse(status_code=200, content={"msg": "No changes applied", "status": True})
        return JSONResponse(status_code=200, content={"msg": "Task updated successfully", "status": True})
    except Exception as e:
        raise HTTPException(status_code=500, detail={"msg": "Something went wrong", "error": str(e)})
