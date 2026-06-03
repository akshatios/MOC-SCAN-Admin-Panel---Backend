from fastapi import APIRouter
from task.views.taskCreate import create_tasks
from task.views.getOperatorTasks import get_operator_tasks
from task.views.editTask import edit_task
from task.views.deleteTask import delete_task
from task.views.getTaskById import get_task_by_id
from booklets.views.getBookletData import get_booklet_data


booklet_router = APIRouter(prefix="/booklet", tags=["booklets"])


booklet_router.add_api_route("/getBookletData", get_booklet_data, methods=["GET"])