"""FastAPI main application for WinAutoKit."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Union, Optional
import logging
import json

from automation.notepad_bot import NotepadBot
from automation.calculator_bot import CalculatorBot
from db.logger import AutomationLogger

logger = logging.getLogger(__name__)
app = FastAPI(
    title="WinAutoKit",
    version="0.1.0",
    description="Desktop Automation Toolkit with Remote API",
)

# Initialize the automation logger
automation_logger = AutomationLogger()


# ============================================================================
# Pydantic Models for Request/Response Validation
# ============================================================================


class NotepadRequest(BaseModel):
    """Request model for Notepad automation."""

    text: str
    filepath: Optional[str] = None  # Optional - defaults to Desktop with auto-generated filename

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "text": "Hello, World! This is automated text.",
                "filepath": "Optional: C:\\Users\\Username\\Documents\\test.txt or just 'myfile' for Desktop",
            }
        }
    )


class CalculatorRequest(BaseModel):
    """Request model for Calculator automation."""

    expression: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "expression": "15 + 27",
            }
        }
    )


class AutomationResponse(BaseModel):
    """Response model for automation endpoints."""

    status: str
    result: str
    timestamp: str
    bot_name: str


class LogEntry(BaseModel):
    """Model for a log entry."""

    id: int
    bot_name: str
    status: str
    message: Optional[str]
    result: Optional[str]
    timestamp: str


# ============================================================================
# Health & Root Endpoints
# ============================================================================


@app.get("/", tags=["Health"])
async def root():
    """Root endpoint - health check."""
    return {
        "message": "WinAutoKit API is running",
        "version": "0.1.0",
        "status": "healthy",
    }


@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
    }


# ============================================================================
# Automation Endpoints
# ============================================================================


@app.post("/run/notepad", response_model=AutomationResponse, tags=["Automation"])
async def run_notepad(request: NotepadRequest):
    """
    Run Notepad automation with given text and optional filepath.

    If filepath is not provided, saves to Desktop with auto-generated filename.
    If just a filename is provided, saves to Desktop with that name.

    Args:
        request: NotepadRequest with text and optional filepath

    Returns:
        AutomationResponse with status, result, and timestamp

    Example:
        POST /run/notepad
        Option 1 - Auto-save to Desktop:
        {
            "text": "Hello World"
        }
        
        Option 2 - Custom Desktop filename:
        {
            "text": "Hello World",
            "filepath": "myfile"
        }
        
        Option 3 - Full path:
        {
            "text": "Hello World",
            "filepath": "C:\\Users\\Username\\Documents\\test.txt"
        }
    """
    try:
        # Validate input
        if not request.text or request.text.strip() == "":
            raise ValueError("Text cannot be empty")

        logger.info(
            f"Starting Notepad automation. Filepath: {request.filepath if request.filepath else 'Desktop (auto-generated)'}"
        )

        # Run the bot (filepath is optional, bot will use Desktop if not provided)
        bot = NotepadBot(timeout=15)
        result = bot.run(text=request.text, filepath=request.filepath)

        # Log the run
        automation_logger.log(
            bot_name="notepad_bot",
            status=result["status"],
            message=result["message"],
            result=result.get("result", request.filepath or "Desktop"),
            timestamp=result["timestamp"],
        )

        return AutomationResponse(
            status=result["status"],
            result=result["message"],
            timestamp=result["timestamp"],
            bot_name="notepad_bot",
        )

    except ValueError as e:
        error_msg = f"Validation error: {str(e)}"
        logger.error(error_msg)
        automation_logger.log(
            bot_name="notepad_bot",
            status="failure",
            message=error_msg,
            result=None,
        )
        raise HTTPException(status_code=400, detail=error_msg)

    except Exception as e:
        error_msg = f"Notepad automation failed: {str(e)}"
        logger.error(error_msg)
        automation_logger.log(
            bot_name="notepad_bot",
            status="failure",
            message=error_msg,
            result=None,
        )
        raise HTTPException(status_code=500, detail=error_msg)


@app.post("/run/calculator", response_model=AutomationResponse, tags=["Automation"])
async def run_calculator(request: CalculatorRequest):
    """
    Run Calculator automation with given expression.

    Args:
        request: CalculatorRequest with expression

    Returns:
        AutomationResponse with status, result, and timestamp

    Example:
        POST /run/calculator
        {
            "expression": "15 + 27"
        }
    """
    try:
        # Validate input
        if not request.expression or not request.expression.strip():
            raise ValueError("Expression cannot be empty")

        logger.info(f"Starting Calculator automation for expression: {request.expression}")

        # Run the bot
        bot = CalculatorBot(timeout=15)
        result = bot.run(expression=request.expression)

        # Log the run
        automation_logger.log(
            bot_name="calculator_bot",
            status=result["status"],
            message=f"Expression: {request.expression}",
            result=result["result"],
            timestamp=result["timestamp"],
        )

        return AutomationResponse(
            status=result["status"],
            result=result["result"],
            timestamp=result["timestamp"],
            bot_name="calculator_bot",
        )

    except ValueError as e:
        error_msg = f"Validation error: {str(e)}"
        logger.error(error_msg)
        automation_logger.log(
            bot_name="calculator_bot",
            status="failure",
            message=error_msg,
            result=None,
        )
        raise HTTPException(status_code=400, detail=error_msg)

    except Exception as e:
        error_msg = f"Calculator automation failed: {str(e)}"
        logger.error(error_msg)
        automation_logger.log(
            bot_name="calculator_bot",
            status="failure",
            message=error_msg,
            result=None,
        )
        raise HTTPException(status_code=500, detail=error_msg)


# ============================================================================
# Logging Endpoints
# ============================================================================


@app.get("/logs", tags=["Logs"])
async def get_all_logs(limit: int = None):
    """
    Get all automation logs from database.

    Args:
        limit: Optional limit on number of records to return

    Returns:
        List of log entries sorted by most recent first

    Example:
        GET /logs?limit=10
    """
    try:
        logs = automation_logger.get_logs(limit=limit)
        return {
            "status": "success",
            "count": len(logs),
            "logs": logs,
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        error_msg = f"Failed to retrieve logs: {str(e)}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)


@app.get("/logs/{bot_name}", tags=["Logs"])
async def get_logs_by_bot(bot_name: str, limit: int = None):
    """
    Get automation logs filtered by bot name.

    Args:
        bot_name: Name of the bot to filter by (e.g., 'notepad_bot', 'calculator_bot')
        limit: Optional limit on number of records to return

    Returns:
        List of log entries for the specified bot

    Example:
        GET /logs/notepad_bot?limit=5
    """
    try:
        # Validate bot name
        valid_bots = ["notepad_bot", "calculator_bot"]
        if bot_name not in valid_bots:
            raise ValueError(f"Invalid bot name. Valid options: {', '.join(valid_bots)}")

        logs = automation_logger.get_logs_by_bot(bot_name=bot_name, limit=limit)
        return {
            "status": "success",
            "bot_name": bot_name,
            "count": len(logs),
            "logs": logs,
            "timestamp": datetime.now().isoformat(),
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    except Exception as e:
        error_msg = f"Failed to retrieve logs for bot '{bot_name}': {str(e)}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)


@app.get("/logs/stats/summary", tags=["Logs"])
async def get_logs_stats():
    """
    Get summary statistics about all automation runs.

    Returns:
        Statistics including total runs, successes, failures, and bot list

    Example:
        GET /logs/stats/summary
    """
    try:
        stats = automation_logger.get_stats()
        return {
            "status": "success",
            "statistics": stats,
            "timestamp": datetime.now().isoformat(),
        }

    except Exception as e:
        error_msg = f"Failed to retrieve statistics: {str(e)}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)


# ============================================================================
# Utility Endpoints
# ============================================================================


@app.delete("/logs/{bot_name}", tags=["Logs"])
async def delete_logs_by_bot(bot_name: str):
    """
    Delete all logs for a specific bot.

    Args:
        bot_name: Name of the bot whose logs should be deleted

    Returns:
        Success status

    Example:
        DELETE /logs/notepad_bot
    """
    try:
        success = automation_logger.delete_logs_by_bot(bot_name=bot_name)
        if success:
            return {
                "status": "success",
                "message": f"Deleted all logs for bot '{bot_name}'",
                "timestamp": datetime.now().isoformat(),
            }
        else:
            raise Exception(f"Failed to delete logs for bot '{bot_name}'")

    except Exception as e:
        error_msg = f"Failed to delete logs: {str(e)}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)


@app.delete("/logs", tags=["Logs"])
async def clear_all_logs():
    """
    Clear all logs from database.

    WARNING: This operation cannot be undone!

    Returns:
        Success status
    """
    try:
        success = automation_logger.clear_all_logs()
        if success:
            return {
                "status": "success",
                "message": "All logs have been cleared",
                "timestamp": datetime.now().isoformat(),
            }
        else:
            raise Exception("Failed to clear logs")

    except Exception as e:
        error_msg = f"Failed to clear logs: {str(e)}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)
