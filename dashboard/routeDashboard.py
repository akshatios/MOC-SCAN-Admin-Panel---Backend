from fastapi import APIRouter
from dashboard.views.totalDetails import get_total_details

dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

dashboard_router.add_api_route("/totalDetails", get_total_details, methods=["GET"])