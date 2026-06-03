from fastapi import APIRouter
from admin.views.getId import getadminid
from admin.views.allAdmin import all_admin
from admin.views.deleteAdmin import delete_admin
from admin.views.editAdmin import edit_admin

admin_router = APIRouter(prefix="/admin", tags=["Admin"])

admin_router.add_api_route("/getall", all_admin, methods=["GET"])
admin_router.add_api_route("/getid/{id}", getadminid, methods=["GET"])
admin_router.add_api_route("/delete/{id}", delete_admin, methods=["DELETE"])
admin_router.add_api_route("/edit/{id}", edit_admin, methods=["PUT"])