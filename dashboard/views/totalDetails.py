from fastapi import Request, Depends
from fastapi.responses import JSONResponse
from core.database import operators_collection, task_collection, admin_collection
from auth.views.checkToken import checkToken
from bson import ObjectId
from helping_function.serilization import serialize_document

async def get_total_details(
    request: Request,
    token: str = Depends(checkToken)
):
    try:
        user_id = getattr(request.state, "userId", None)
        if not user_id:
            return JSONResponse(status_code=401, content={"err": "Unauthorized"})

        role = str(getattr(request.state, "role", "") or "").lower()

        operator_filter = {}
        task_filter = {}

        if role == "admin":
            admin = await admin_collection.find_one({"_id": ObjectId(user_id)}, {"name": 1})
            admin_name = admin.get("name", "") if admin else ""
            admin_operators = await operators_collection.find(
                {
                    "$or": [
                        {"createdBy": user_id},
                        {"createdBy": ObjectId(user_id)},
                        {"assignedadmin": admin_name}
                    ]
                },
                {"_id": 1}
            ).to_list(length=None)
            operator_ids = [op["_id"] for op in admin_operators]
            operator_filter = {"_id": {"$in": operator_ids}}
            task_filter = {"operator_id": {"$in": operator_ids}}
        elif role != "superadmin":
            return JSONResponse(status_code=403, content={"err": "Forbidden"})

        total_operators = await operators_collection.count_documents(operator_filter)
        total_tasks = await task_collection.count_documents(task_filter)
        total_admins = await admin_collection.count_documents({"role": {"$not": {"$regex": "^superadmin$", "$options": "i"}}})

        total_pending = await task_collection.count_documents({**task_filter, "status": "pending"})
        total_completed = await task_collection.count_documents({**task_filter, "status": "completed"})
        total_in_progress = await task_collection.count_documents({**task_filter, "status": "in_progress"})

        latest_tasks = await task_collection.find(
            task_filter,
            {"_id": 1, "status": 1}
        ).sort("updatedAt", -1).limit(5).to_list(length=5)

        latest_tasks = await serialize_document(latest_tasks)

        details = {
            "total_operators": total_operators,
            "total_tasks": total_tasks,
            "total_admins": total_admins,
            "pending_tasks": total_pending,
            "completed_tasks": total_completed,
            "in_progress_tasks": total_in_progress,
            "latest_tasks": latest_tasks
        }

        return JSONResponse(
            status_code=200,
            content={"data": details}
        )

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"err": str(e)}
        )