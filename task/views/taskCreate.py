from statistics import mode
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from core.database import operators_collection, task_collection
from auth.views.checkToken import checkToken
from bson import ObjectId
from datetime import datetime
from typing import Literal, Optional
import uuid

router = APIRouter()


# ✅ Use alias="type" so JSON sends "type" but code uses "task_type"
class TaskItem(BaseModel):
    description: str
    noOfbooklet: int
    formate: Literal["pdf", "jpg", "png", "bmp", "tiff", "multi-tiff"]
    save: Literal["local", "cloud"]
    task_type: Literal["single_page", "double_page"] = Field(..., alias="type")
    booklet_code : str = Field(..., alias="booklet_code")
    task_name : str = Field(..., alias="task_name")
    deadline: datetime | None = Field(None, alias="deadline")
    resolution: Optional[str] = None
    dpi : Optional[int] = None
    crop: Optional[bool] = None
    deskew: Optional[bool] = None
    color_mode: Optional[str] = None
    bit_size : Optional[str] = None
    classCode: str
    noOfPages: str


class CreateTaskRequest(BaseModel):
    tasks: list[TaskItem]


def validate_task(task: TaskItem):
    if not task.description.strip():
        raise HTTPException(status_code=400, detail={"msg": "description cannot be empty"})
    if task.noOfbooklet <= 0:
        raise HTTPException(status_code=400, detail={"msg": "noOfbooklet must be a positive integer"})
    if not task.noOfbooklet:
        raise HTTPException(status_code=400, detail={"msg": "noOfbooklet is required"})
    if not task.classCode.strip():
        raise HTTPException(status_code=400, detail={"msg": "classCode cannot be empty"})
    if not task.noOfPages.strip():
        raise HTTPException(status_code=400, detail={"msg": "noOfPages cannot be empty"})

async def create_tasks(
    operator_id: str,
    payload: CreateTaskRequest,
    token: str = Depends(checkToken),
):
    try:
        obj_operator_id = ObjectId(operator_id)
    except Exception:
        raise HTTPException(status_code=400, detail={"msg": "invalid operator_id format"})

    existing_operator = await operators_collection.find_one({"_id": obj_operator_id})
    if not existing_operator:
        raise HTTPException(status_code=404, detail={"msg": "operator not found"})

    if not payload.tasks:
        raise HTTPException(status_code=400, detail={"msg": "tasks list cannot be empty"})

    now = datetime.now()

    tasks = []
    for task in payload.tasks:
        validate_task(task)
        tasks.append({
            "operator_id": obj_operator_id,
            "description": task.description.strip(),
            "noOfbooklet": [
                {"id": str(uuid.uuid4()), "status": "pending"}
                for _ in range(task.noOfbooklet)
            ],
            "formate": task.formate,
            "save": task.save,
            "type": task.task_type,
            "bookletCode": task.booklet_code,
            "resolution": task.resolution,
            "dpi": task.dpi,
            "crop": task.crop,
            "deskew": task.deskew,
            "colorMode": task.color_mode,
            "bitSize": task.bit_size,
            "taskName": task.task_name,
            "deadline": task.deadline,
            "classCode": task.classCode,
            "noOfPages": task.noOfPages,
            "status": "pending",
            "createdAt": now,
            "updatedAt": now,
        })

    result = await task_collection.insert_many(tasks)
    task_ids = result.inserted_ids

    await operators_collection.update_one(
        {"_id": obj_operator_id},
        {
            "$addToSet": {"tasks": {"$each": task_ids}},
            "$set": {"updatedAt": now},
        },
    )

    return {
        "msg": "tasks created successfully",
        "task_ids": [str(tid) for tid in task_ids],
        "count": len(task_ids),
    }