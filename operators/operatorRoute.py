from fastapi import APIRouter
from operators.views.createoperator import create_operator
from operators.views.getAlloperator import get_all_operators
from operators.views.deleteOperator import delete_operator
from operators.views.editOperator import edit_operator
from operators.views.getOperatorById import get_operator_by_id

operator_router = APIRouter(prefix="/operator", tags=["Operator"])

operator_router.add_api_route("/createoperator", create_operator, methods=["POST"])
operator_router.add_api_route("/getAllOperator", get_all_operators, methods=["GET"])
operator_router.add_api_route("/delete/{id}", delete_operator, methods=["DELETE"])
operator_router.add_api_route("/edit/{id}", edit_operator, methods=["PUT"])
operator_router.add_api_route("/get/{id}", get_operator_by_id, methods=["GET"])