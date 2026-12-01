from task_tracker_basics.routers.auth import auth_router
from task_tracker_basics.routers.tasks import tasks_router

from fastapi import FastAPI


app = FastAPI(title="Task Tracker AI API")
app.include_router(auth_router)
app.include_router(tasks_router)

