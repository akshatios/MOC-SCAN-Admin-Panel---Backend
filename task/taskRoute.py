from fastapi import APIRouter
from task.views.taskCreate import create_tasks
from task.views.getOperatorTasks import get_operator_tasks
from task.views.editTask import edit_task
from task.views.deleteTask import delete_task
from task.views.getTaskById import get_task_by_id
from task.views.getCourses import get_courses
from task.views.getSubjects import get_subjects
from task.views.getSchemaPages import get_schema_pages


task_router = APIRouter(prefix="/tasks", tags=["Tasks"])

task_router.add_api_route("/create/{operatorId}", create_tasks, methods=["POST"])
task_router.add_api_route("/getAllTasks", get_operator_tasks, methods=["GET"])
task_router.add_api_route("/edit/{task_id}", edit_task, methods=["PUT"])
task_router.add_api_route("/delete/{task_id}", delete_task, methods=["DELETE"])
task_router.add_api_route("/get/{task_id}", get_task_by_id, methods=["GET"])
task_router.add_api_route("/getCourses", get_courses, methods=["GET"])
task_router.add_api_route("/getSubjects", get_subjects, methods=["GET"])
task_router.add_api_route("/getSchemaPages", get_schema_pages, methods=["GET"])