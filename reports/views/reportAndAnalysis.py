from fastapi import Depends, Request
from fastapi.responses import JSONResponse
from bson import ObjectId
from datetime import datetime
from core.database import task_collection, operators_collection, admin_collection, document_collection
from helping_function.serilization import serialize_document
from auth.views.checkToken import checkToken


async def report_and_analysis(request: Request, token: str = Depends(checkToken)):
    try:
        role = str(getattr(request.state, "role", "") or "").lower()
        user_id = getattr(request.state, "userId", None)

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
            return JSONResponse(status_code=403, content={"msg": "Forbidden"})

        now = datetime.now()

        # ── Task Summary ──────────────────────────────────────────
        total_tasks = await task_collection.count_documents(task_filter)
        pending = await task_collection.count_documents({**task_filter, "status": "pending"})
        in_progress = await task_collection.count_documents({**task_filter, "status": "in_progress"})
        completed = await task_collection.count_documents({**task_filter, "status": "completed"})
        overdue = await task_collection.count_documents({
            **task_filter,
            "deadline": {"$lt": now},
            "status": {"$in": ["pending", "in_progress"]}
        })

        # ── Task Per Operator ─────────────────────────────────────
        task_per_operator_pipeline = [
            {"$match": task_filter},
            {
                "$group": {
                    "_id": "$operator_id",
                    "total": {"$sum": 1},
                    "completed": {"$sum": {"$cond": [{"$eq": ["$status", "completed"]}, 1, 0]}},
                    "pending": {"$sum": {"$cond": [{"$eq": ["$status", "pending"]}, 1, 0]}},
                    "in_progress": {"$sum": {"$cond": [{"$eq": ["$status", "in_progress"]}, 1, 0]}}
                }
            },
            {
                "$lookup": {
                    "from": "operators",
                    "localField": "_id",
                    "foreignField": "_id",
                    "as": "operatorInfo"
                }
            },
            {
                "$project": {
                    "operator": {"$arrayElemAt": ["$operatorInfo.name", 0]},
                    "total": 1,
                    "completed": 1,
                    "pending": 1,
                    "in_progress": 1,
                    "completion_rate": {
                        "$cond": [
                            {"$eq": ["$total", 0]}, 0,
                            {"$multiply": [{"$divide": ["$completed", "$total"]}, 100]}
                        ]
                    }
                }
            }
        ]
        task_per_operator = await task_collection.aggregate(task_per_operator_pipeline).to_list(length=None)

        # ── Operator Performance ──────────────────────────────────
        operator_pipeline = [
            {"$match": operator_filter},
            {
                "$lookup": {
                    "from": "tasks",
                    "localField": "_id",
                    "foreignField": "operator_id",
                    "as": "taskInfo"
                }
            },
            {
                "$project": {
                    "name": 1,
                    "email": 1,
                    "assignedadmin": 1,
                    "total_tasks": {"$size": "$taskInfo"},
                    "completed": {
                        "$size": {
                            "$filter": {
                                "input": "$taskInfo",
                                "as": "t",
                                "cond": {"$eq": ["$$t.status", "completed"]}
                            }
                        }
                    },
                    "pending": {
                        "$size": {
                            "$filter": {
                                "input": "$taskInfo",
                                "as": "t",
                                "cond": {"$eq": ["$$t.status", "pending"]}
                            }
                        }
                    },
                    "in_progress": {
                        "$size": {
                            "$filter": {
                                "input": "$taskInfo",
                                "as": "t",
                                "cond": {"$eq": ["$$t.status", "in_progress"]}
                            }
                        }
                    },
                    "is_idle": {"$eq": [{"$size": "$taskInfo"}, 0]},
                    "completion_rate": {
                        "$cond": [
                            {"$eq": [{"$size": "$taskInfo"}, 0]}, 0,
                            {
                                "$multiply": [
                                    {
                                        "$divide": [
                                            {
                                                "$size": {
                                                    "$filter": {
                                                        "input": "$taskInfo",
                                                        "as": "t",
                                                        "cond": {"$eq": ["$$t.status", "completed"]}
                                                    }
                                                }
                                            },
                                            {"$size": "$taskInfo"}
                                        ]
                                    },
                                    100
                                ]
                            }
                        ]
                    }
                }
            }
        ]
        operators = await operators_collection.aggregate(operator_pipeline).to_list(length=None)
        total_operators = len(operators)
        idle_operators = sum(1 for op in operators if op.get("is_idle"))

        # ── Booklet Report ────────────────────────────────────────
        booklet_pipeline = [
            {"$match": task_filter},
            {
                "$lookup": {
                    "from": "document",
                    "localField": "_id",
                    "foreignField": "taskId",
                    "as": "documentInfo"
                }
            },
            {
                "$group": {
                    "_id": "$bookletCode",
                    "total_pages": {"$sum": "$page"},
                    "total_tasks": {"$sum": 1},
                    "formats": {"$addToSet": "$formate"},
                    "uploaded": {
                        "$sum": {"$cond": [{"$gt": [{"$size": "$documentInfo"}, 0]}, 1, 0]}
                    },
                    "not_uploaded": {
                        "$sum": {"$cond": [{"$eq": [{"$size": "$documentInfo"}, 0]}, 1, 0]}
                    }
                }
            },
            {"$sort": {"_id": 1}}
        ]
        booklets = await task_collection.aggregate(booklet_pipeline).to_list(length=None)

        format_pipeline = [
            {"$match": task_filter},
            {"$group": {"_id": "$formate", "count": {"$sum": 1}}}
        ]
        format_breakdown = await task_collection.aggregate(format_pipeline).to_list(length=None)

        save_pipeline = [
            {"$match": task_filter},
            {"$group": {"_id": "$save", "count": {"$sum": 1}}}
        ]
        save_breakdown = await task_collection.aggregate(save_pipeline).to_list(length=None)

        # ── Admin Report (superadmin only) ────────────────────────
        admin_report = []
        if role == "superadmin":
            admin_pipeline = [
                {"$match": {"role": {"$not": {"$regex": "^superadmin$", "$options": "i"}}}},
                {
                    "$lookup": {
                        "from": "operators",
                        "let": {"adminName": "$name"},
                        "pipeline": [
                            {"$match": {"$expr": {"$eq": ["$assignedadmin", "$$adminName"]}}}
                        ],
                        "as": "operatorInfo"
                    }
                },
                {
                    "$addFields": {"operator_ids": "$operatorInfo._id"}
                },
                {
                    "$lookup": {
                        "from": "tasks",
                        "let": {"opIds": "$operator_ids"},
                        "pipeline": [
                            {"$match": {"$expr": {"$in": ["$operator_id", "$$opIds"]}}}
                        ],
                        "as": "taskInfo"
                    }
                },
                {
                    "$project": {
                        "name": 1,
                        "email": 1,
                        "role": 1,
                        "total_operators": {"$size": "$operatorInfo"},
                        "total_tasks": {"$size": "$taskInfo"},
                        "completed_tasks": {
                            "$size": {
                                "$filter": {
                                    "input": "$taskInfo",
                                    "as": "t",
                                    "cond": {"$eq": ["$$t.status", "completed"]}
                                }
                            }
                        },
                        "pending_tasks": {
                            "$size": {
                                "$filter": {
                                    "input": "$taskInfo",
                                    "as": "t",
                                    "cond": {"$eq": ["$$t.status", "pending"]}
                                }
                            }
                        }
                    }
                }
            ]
            admin_report = await admin_collection.aggregate(admin_pipeline).to_list(length=None)
            admin_report = await serialize_document(admin_report)

        # ── Serialize all ─────────────────────────────────────────
        task_per_operator = await serialize_document(task_per_operator)
        operators = await serialize_document(operators)
        booklets = await serialize_document(booklets)
        format_breakdown = await serialize_document(format_breakdown)
        save_breakdown = await serialize_document(save_breakdown)

        return JSONResponse(status_code=200, content={
            "data": {
                "task_report": {
                    "summary": {
                        "total": total_tasks,
                        "pending": pending,
                        "in_progress": in_progress,
                        "completed": completed,
                        "overdue": overdue
                    },
                    "per_operator": task_per_operator
                },
                "operator_report": {
                    "summary": {
                        "total_operators": total_operators,
                        "active_operators": total_operators - idle_operators,
                        "idle_operators": idle_operators
                    },
                    "operators": operators
                },
                "booklet_report": {
                    "booklets": booklets,
                    "format_breakdown": format_breakdown,
                    "save_breakdown": save_breakdown
                },
                **({"admin_report": admin_report} if role == "superadmin" else {})
            },
            "status": True
        })

    except Exception as e:
        return JSONResponse(status_code=500, content={"err": str(e)})
