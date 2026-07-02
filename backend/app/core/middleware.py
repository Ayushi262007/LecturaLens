from fastapi import Request, status
from fastapi.responses import JSONResponse
from backend.app.core.logger import logger
from backend.app.core.exceptions import BaseAPIException

async def error_handling_middleware(request: Request, call_next):
    """
    Global exception handling middleware.
    Why it exists: To catch unhandled exceptions globally and prevent the app from crashing while returning a standardized error response.
    Responsibilities: Catch exceptions, log them appropriately, return JSONResponse.
    How it connects: Registered in main.py.
    Future AI Modules: Will catch model timeouts, GPU OOM errors, API rate limits gracefully.
    """
    try:
        response = await call_next(request)
        return response
    except BaseAPIException as e:
        logger.warning(f"API Exception: {e.detail}")
        return JSONResponse(
            status_code=e.status_code,
            content={"error": e.detail, "code": e.status_code}
        )
    except Exception as e:
        logger.error(f"Unhandled Server Error: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"error": "Internal Server Error", "details": str(e)}
        )
