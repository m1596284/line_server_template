import time
import uuid
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from infrastructure.logger import AppLogger


class LoggingMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.logger = AppLogger.create_logger("log_middleware")
        self.logger.info("LoggingMiddleware initialized")

    async def dispatch(self, request: Request, call_next):
        # Set unique trace ID for each request
        trace_id = str(uuid.uuid4())
        AppLogger.set_trace_id(trace_id)

        # Log request start
        start_time = time.time()
        self.logger.info(f"Request started: {request.method} {request.url}")

        # Execute request
        response: Response = await call_next(request)

        # Calculate processing time
        process_time = time.time() - start_time

        # Log request completion
        self.logger.info(f"Request completed: {request.method} {request.url} - " f"Status: {response.status_code} - Processing time: {process_time:.4f}s")

        # Add trace ID to response headers
        response.headers["X-Trace-ID"] = trace_id

        return response
