from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from task_tracker_basics.services import AIServiceError, GeminiClient, get_ai_client

from task_tracker_basics.database import get_db_session
from task_tracker_basics.schemas.task import TaskResponse, TaskCreate, TaskUpdate, TaskSummaryResponse
from task_tracker_basics.auth.dependencies import get_current_user
from task_tracker_basics.models import UserORM, TaskORM
from task_tracker_basics.crud import create_task
from task_tracker_basics.crud import get_tasks, get_task, update_task, delete_task

tasks_router = APIRouter(prefix = "/tasks", tags = ["tasks"])

SessionDep = Annotated[AsyncSession, Depends(get_db_session)]
CurrentUserDep = Annotated[UserORM, Depends(get_current_user)]
AIClientDep = Annotated[GeminiClient, Depends(get_ai_client)]

async def get_owned_task_or_404(
    session: AsyncSession, task_id: int, user_id: int
) -> TaskORM:
    task = await get_task(session, task_id, user_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return task

@tasks_router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED,)
async def create_task_endpoint(
    task: TaskCreate, 
    current_user: Annotated[UserORM, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db_session)]
) -> TaskORM:
    return await create_task(session=session, user_id=current_user.id, data=task)

@tasks_router.get("", response_model=list[TaskResponse])
async def list_tasks(
    current_user: CurrentUserDep,
    session: SessionDep,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[TaskORM]:
    return await get_tasks(session, current_user.id, skip, limit)

@tasks_router.get("/{task_id}", response_model=TaskResponse)
async def get_task_endpoint(
    task_id: int, current_user: CurrentUserDep, session: SessionDep
) -> TaskORM:
    return await get_owned_task_or_404(session, task_id, current_user.id)

@tasks_router.patch("/{task_id}", response_model=TaskResponse)
async def update_task_endpoint(
    task_id: int,
    data: TaskUpdate,
    current_user: CurrentUserDep,
    session: SessionDep,
) -> TaskORM:
    task = await get_owned_task_or_404(session, task_id, current_user.id)
    return await update_task(session, task, data)

@tasks_router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task_endpoint(
    task_id: int, current_user: CurrentUserDep, session: SessionDep
) -> None:
    task = await get_owned_task_or_404(session, task_id, current_user.id)
    await delete_task(session, task)

@tasks_router.post("/{task_id}/summarize", response_model=TaskSummaryResponse)
async def summarize_task(
    task_id: int,
    current_user: CurrentUserDep,
    session: SessionDep,
    ai_client: AIClientDep,
) -> TaskSummaryResponse:
    task = await get_owned_task_or_404(session, task_id, current_user.id)

    text = task.title if not task.description else f"{task.title}\n\n{task.description}"

    try:
        summary = await ai_client.summarize(text)
    except AIServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="AI service is unavailable",
        ) from exc

    return TaskSummaryResponse(task_id=task.id, summary=summary)