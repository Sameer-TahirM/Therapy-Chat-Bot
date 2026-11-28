"""
Mental Health Chatbot - FastAPI Application
Main driver file for the application
"""

import logging
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from logging_config import setup_logging, LOGS_DIR, MAIN_LOG_FILE, QUERY_LOG_FILE
from router import router

# Load environment variables
load_dotenv()

# Configure logging (UTF-8 safe, idempotent - see logging_config.py)
setup_logging()

logger = logging.getLogger("main")

# Initialize FastAPI application
logger.info("Initializing Mental Health Chatbot API...")
logger.info(f"Logs directory: {LOGS_DIR}")
logger.info(f"App log file: {MAIN_LOG_FILE}")
logger.info(f"Query log file: {QUERY_LOG_FILE}")

app = FastAPI(
    title="Mental Health Chatbot",
    description="An AI-powered chatbot for mental health support and guidance",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
logger.info("CORS middleware configured")

# Include routers
app.include_router(router, prefix="/api", tags=["chat"])
logger.info("Routers registered successfully")


@app.on_event("startup")
async def startup_event():
    """Log startup event"""
    logger.info("=" * 60)
    logger.info("Mental Health Chatbot API started successfully!")
    logger.info(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("API docs available at: http://localhost:8000/docs")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Log shutdown event"""
    logger.info("Mental Health Chatbot API shutting down...")


@app.get("/")
async def root():
    """Health check endpoint"""
    logger.info("Health check endpoint called")
    return {
        "status": "healthy",
        "message": "Mental Health Chatbot API is running"
    }


if __name__ == "__main__":
    import uvicorn
    logger.info("Starting server with uvicorn...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
