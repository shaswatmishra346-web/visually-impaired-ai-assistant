"""
Request ID Middleware
Generates and propagates correlation IDs for request tracing.
"""

import uuid
from typing import Optional

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware to generate and propagate request IDs (correlation IDs).

    - Generates a unique request ID for each incoming request
    - Propagates existing X-Request-ID header if present
    - Adds X-Request-ID to response headers
    - Makes request ID available in request.state.request_id
    """

    def __init__(
        self,
        app: ASGIApp,
        header_name: str = "X-Request-ID",
        generate_if_missing: bool = True
    ):
        super().__init__(app)
        self.header_name = header_name
        self.generate_if_missing = generate_if_missing

    async def dispatch(self, request: Request, call_next):
        # Get or generate request ID
        request_id = request.headers.get(self.header_name)

        if not request_id and self.generate_if_missing:
            request_id = str(uuid.uuid4())
        elif not request_id:
            request_id = ""

        # Store in request state for access in route handlers
        request.state.request_id = request_id

        # Process request
        response = await call_next(request)

        # Add request ID to response headers
        if request_id:
            response.headers[self.header_name] = request_id

        return response


def get_request_id(request: Request) -> str:
    """
    Get the request ID from request state.

    Args:
        request: FastAPI Request object

    Returns:
        Request ID string or empty string if not set
    """
    return getattr(request.state, "request_id", "")


class WebSocketRequestIDMiddleware:
    """
    Middleware-like class for WebSocket request ID handling.
    Can be used to extract/set request ID in WebSocket connections.
    """

    def __init__(self, header_name: str = "X-Request-ID"):
        self.header_name = header_name

    def get_request_id(self, websocket) -> str:
        """Get request ID from WebSocket headers."""
        headers = dict(websocket.scope.get("headers", []))
        header_key = self.header_name.lower().encode()
        if header_key in headers:
            return headers[header_key].decode()
        return str(uuid.uuid4())