import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from app.repositories.task_repository import TaskRepository
from app.schemas.task import TaskCreate, TaskUpdate
from app.models.task import Task

logger = logging.getLogger(__name__)

class TaskService:
    def __init__(self):
        self.repository = TaskRepository()

    def create_task(self, db: Session, task_in: TaskCreate) -> Task:
        logger.info(f"Creating task with title: {task_in.title}")
        return self.repository.create(db, task_in)

    def get_task(self, db: Session, task_id: int) -> Optional[Task]:
        logger.info(f"Fetching task with ID: {task_id}")
        task = self.repository.get_by_id(db, task_id)
        
        # BUG 2: Accessing property of a None object if task is not found
        # This will raise AttributeError: 'NoneType' object has no attribute 'title'
        if task:
            logger.info(f"Retrieved task details: title='{task.title}', priority='{task.priority}'")
        
        if not task:
            return None
        return task

    def get_tasks(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        is_completed: Optional[bool] = None,
        priority: Optional[str] = None,
        sort_by: Optional[str] = None,
    ) -> List[Task]:
        logger.info("Fetching all tasks from database...")
        return self.repository.get_tasks(
            db,
            skip=skip,
            limit=limit,
            is_completed=is_completed,
            priority=priority,
            sort_by=sort_by,
        )

    def update_task(self, db: Session, task_id: int, task_in: TaskUpdate) -> Optional[Task]:
        logger.info(f"Updating task with ID: {task_id}")
        # Note: we use get_by_id directly to avoid triggering Bug 2 during update checks,
        # or we could design the service to check existency first. Let's use get_by_id directly:
        db_task = self.repository.get_by_id(db, task_id)
        if not db_task:
            return None
        return self.repository.update(db, db_task, task_in)

    def delete_task(self, db: Session, task_id: int) -> Optional[Task]:
        logger.info(f"Deleting task with ID: {task_id}")
        db_task = self.repository.get_by_id(db, task_id)
        if not db_task:
            return None
        return self.repository.delete(db, db_task)

    def get_task_stats(self, db: Session) -> dict:
        logger.info("Calculating task completion metrics...")
        tasks = self.repository.get_tasks(db, limit=1000)
        total_count = len(tasks)
        completed_count = sum(1 for t in tasks if t.is_completed)
        
        # BUG 4: Divides completed_count by total_count without verifying total_count > 0.
        # This raises ZeroDivisionError: division by zero if there are no tasks in the database.
        completion_rate = completed_count / total_count if total_count > 0 else 0
        
        return {
            "completed_count": completed_count,
            "total_count": total_count,
            "completion_rate": round(completion_rate * 100, 2),
        }
