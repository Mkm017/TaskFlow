import logging
from typing import Any, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import json

from app.api import deps
from app.schemas.task import TaskCreate, TaskUpdate, TaskResponse, TaskStatsResponse
from app.services.task_service import TaskService

router = APIRouter()
task_service = TaskService()
logger = logging.getLogger(__name__)

# Map internal db task back to TaskResponse with deserialized metadata
def map_to_response(db_task) -> TaskResponse:
    metadata_dict = None
    if db_task.metadata_json:
        try:
            metadata_dict = json.loads(db_task.metadata_json)
        except Exception:
            metadata_dict = None
            
    return TaskResponse(
        id=db_task.id,
        title=db_task.title,
        description=db_task.description,
        is_completed=db_task.is_completed,
        priority=db_task.priority,
        due_date=db_task.due_date,
        metadata=metadata_dict,
        created_at=db_task.created_at,
        updated_at=db_task.updated_at
    )

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    *,
    db: Session = Depends(deps.get_db),
    task_in: TaskCreate,
) -> Any:
    logger.info("Handling POST request to create task...")
    
    # BUG 3: Access metadata sub-key "category" using bracket notation.
    # If the user sends a non-null metadata object but omits the "category" key, this will raise a KeyError.
    if task_in.metadata is not None:
        logger.info("Inspecting task metadata for categorization...")
        category = task_in.metadata.get("category", "default")  # Will raise KeyError if 'category' key is absent
        logger.info(f"Task classified successfully under category: {category}")
        
    db_task = task_service.create_task(db=db, task_in=task_in)
    return map_to_response(db_task)

@router.get("/stats", response_model=TaskStatsResponse)
def get_task_stats(db: Session = Depends(deps.get_db)) -> Any:
    logger.info("Handling GET request for task statistics...")
    # This will trigger Bug 4 (ZeroDivisionError) if database is empty
    stats = task_service.get_task_stats(db=db)
    return stats

@router.get("/", response_model=List[TaskResponse])
def read_tasks(
    db: Session = Depends(deps.get_db),
    skip: int = 0,
    limit: int = 100,
    is_completed: Optional[bool] = None,
    priority: Optional[str] = None,
    sort_by: Optional[str] = None,
) -> Any:
    logger.info(f"Handling GET request to list tasks (is_completed={is_completed}, priority={priority}, sort_by={sort_by})...")
    # This will trigger Bug 1 (SQLite OperationalError) if sort_by == "due_date"
    db_tasks = task_service.get_tasks(
        db=db,
        skip=skip,
        limit=limit,
        is_completed=is_completed,
        priority=priority,
        sort_by=sort_by
    )
    return [map_to_response(t) for t in db_tasks]

@router.get("/{task_id}", response_model=TaskResponse)
def read_task(
    task_id: int,
    db: Session = Depends(deps.get_db),
) -> Any:
    logger.info(f"Handling GET request to retrieve task {task_id}...")
    # This will trigger Bug 2 (NoneType AttributeError) if task_id does not exist
    db_task = task_service.get_task(db=db, task_id=task_id)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return map_to_response(db_task)

@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    *,
    db: Session = Depends(deps.get_db),
    task_id: int,
    task_in: TaskUpdate,
) -> Any:
    logger.info(f"Handling PUT request to update task {task_id}...")
    db_task = task_service.update_task(db=db, task_id=task_id, task_in=task_in)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return map_to_response(db_task)

@router.delete("/{task_id}", response_model=TaskResponse)
def delete_task(
    *,
    db: Session = Depends(deps.get_db),
    task_id: int,
) -> Any:
    logger.info(f"Handling DELETE request for task {task_id}...")
    db_task = task_service.delete_task(db=db, task_id=task_id)
    if db_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    return map_to_response(db_task)
