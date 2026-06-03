from fastapi import APIRouter
from auth.authRoute import auth_router
from admin.adminRoute import admin_router
from operators.operatorRoute import operator_router
from task.taskRoute import task_router
from dashboard.routeDashboard import dashboard_router
from booklets.bookletRoute import booklet_router
from reports.reportsRoute import reports_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(admin_router)
api_router.include_router(operator_router)
api_router.include_router(task_router)
api_router.include_router(dashboard_router)
api_router.include_router(booklet_router)
api_router.include_router(reports_router)