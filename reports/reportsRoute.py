from fastapi import APIRouter
from reports.views.reportAndAnalysis import report_and_analysis

reports_router = APIRouter(prefix="/reports", tags=["Reports"])

reports_router.add_api_route("/reportAndAnalysis", report_and_analysis, methods=["GET"])
