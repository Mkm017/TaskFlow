import json
import logging
from typing import List, Optional
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate

logger = logging.getLogger(__name__)

class TaskRepository:
    def get_by_id(self, db: Session, task_id: int) -> Optional[Task]:
        return db.query(Task).filter(Task.id == task_id).first()

    def get_tasks(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        is_completed: Optional[bool] = None,
        priority: Optional[str] = None,
        sort_by: Optional[str] = None,
    ) -> List[Task]:
        query = db.query(Task)
        
        if is_completed is not None:
            query = query.filter(Task.is_completed == is_completed)
            
        if priority is not None:
            query = query.filter(Task.priority == priority)

        if sort_by == "due_date":
            # BUG 1: Sort by non-existent column "due_datetime" instead of "due_date"
            # This causes: sqlalchemy.exc.OperationalError: no such column: tasks.due_date
            logger.info("Listing tasks sorted by due_date (applying custom sorting)...")
            query = query.order_by(text("tasks.due_date"))
        else:
            query = query.order_by(Task.created_at.desc())
            
        return query.offset(skip).limit(limit).all()

    def create(self, db: Session, task_in: TaskCreate) -> Task:
        metadata_str = json.dumps(task_in.metadata) if task_in.metadata is not None else None
        db_task = Task(
            title=task_in.title,
            description=task_in.description,
            is_completed=task_in.is_completed,
            priority=task_in.priority,
            due_date=task_in.due_date,
            metadata_json=metadata_str,
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    def update(self, db: Session, db_task: Task, task_in: TaskUpdate) -> Task:
        update_data = task_in.model_dump(exclude_unset=True)
        
        for field in update_data:
            if field == "metadata":
                db_task.metadata_json = (
                    json.dumps(update_data["metadata"])
                    if update_data["metadata"] is not None
                    else None
                )
            else:
                setattr(db_task, field, update_data[field])
                
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        return db_task

    def delete(self, db: Session, db_task: Task) -> Task:
        db.delete(db_task)
        db.commit()
        return db_task
