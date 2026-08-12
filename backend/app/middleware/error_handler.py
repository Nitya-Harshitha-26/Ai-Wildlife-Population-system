"""
Global error handler middleware.
Catches and formats all exceptions for consistent error responses.
"""

from typing import Union
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError

from app.core.exceptions import BaseAppException
from app.core.logging import get_logger

logger = get_logger(__name__)


async def base_app_exception_handler(
    request: Request,
    exc: BaseAppException,
) -> JSONResponse:
    """
    Handle custom application exceptions.
    
    Args:
        request: Incoming request
        exc: Application exception
        
    Returns:
        JSONResponse: Formatted error response
    """
    logger.error(
        f"Application exception: {exc.error_code}",
        extra={
            "request_id": getattr(request.state, "request_id", None),
            "path": request.url.path,
            "method": request.method,
            "error_code": exc.error_code,
            "error_message": exc.message,
            "details": exc.details,
        }
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_dict(),
    )


async def validation_exception_handler(
    request: Request,
    exc: Union[RequestValidationError, ValidationError],
) -> JSONResponse:
    """
    Handle validation errors from Pydantic.
    
    Args:
        request: Incoming request
        exc: Validation exception
        
    Returns:
        JSONResponse: Formatted error response
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
        })
    
    logger.warning(
        f"Validation error: {len(errors)} errors",
        extra={
            "request_id": getattr(request.state, "request_id", None),
            "path": request.url.path,
            "method": request.method,
            "errors": errors,
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error_code": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "details": {"errors": errors},
        },
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    """
    Handle all unhandled exceptions.
    
    Args:
        request: Incoming request
        exc: Unhandled exception
        
    Returns:
        JSONResponse: Formatted error response
    """
    logger.error(
        f"Unhandled exception: {type(exc).__name__}",
        extra={
            "request_id": getattr(request.state, "request_id", None),
            "path": request.url.path,
            "method": request.method,
            "error": str(exc),
        },
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_ERROR",
            "message": "An unexpected error occurred",
            "details": {} if not isinstance(exc, Exception) else {"error": str(exc)},
        },
    )
