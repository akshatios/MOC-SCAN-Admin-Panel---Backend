from fastapi import APIRouter
from auth.views.adminRegister import register_admin
from auth.views.adminLogin import admin_login


auth_router = APIRouter(prefix="/admin", tags=["Auth"])

auth_router.add_api_route("/registerAdmin", register_admin, methods=["POST"])
auth_router.add_api_route("/login", admin_login, methods=["POST"])