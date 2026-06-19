import logging
from logging.handlers import RotatingFileHandler
import os
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.api.v1.endpoints.tasks import router as tasks_router

# 1. Setup Logging Config
def setup_logging():
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "application.log")
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Format: Timestamp - Name - Level - Message
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # File Handler (append mode)
    file_handler = RotatingFileHandler(
        log_file, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)
    root_logger.addHandler(file_handler)
    
    # Console Handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)

setup_logging()
logger = logging.getLogger("app.main")
logger.info("Logging configured successfully. Starting application initialization...")

# 2. Database Initialization
try:
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized successfully.")
except Exception as e:
    logger.exception(f"Failed to initialize database tables: {e}")

# 3. Create FastAPI App
app = FastAPI(
    title="TaskFlow API",
    description="A professional Task Management API with intentional bugs for AutoHeal AI validation",
    version="1.0.0",
)

# CORS Middleware for local integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. Global Exception Logging Middleware
@app.middleware("http")
async def exception_logging_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except Exception as exc:
        # Capture unhandled exceptions with full stack trace using logger.exception()
        logger.exception(
            f"Unhandled exception during request {request.method} '{request.url.path}': {exc}"
        )
        return JSONResponse(
            status_code=500,
            content={
                "detail": "Internal Server Error",
                "error": exc.__class__.__name__,
                "message": str(exc),
            },
        )

# 5. Register Routes
# API V1 Endpoints
app.include_router(tasks_router, prefix="/api/v1/tasks", tags=["tasks"])

# Health Check
@app.get("/healthz", tags=["health"])
def health_check():
    return {"status": "healthy"}

# 6. Mount Static Frontend (Mount this LAST so it doesn't shadow api endpoints)
# Create app/static folder if it doesn't exist to prevent mounting errors
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)

app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

logger.info("Application initialized. Static frontend mounted at '/'")
