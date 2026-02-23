import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("app")

class AccessLogMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):
        start = time.time()
        rid = getattr(request.state, "request_id", "-")

        try:
            response = await call_next(request)

            latency_ms = (time.time() - start) * 1000

            logger.info(
                "request_completed",
                extra={
                    "request_id": rid,
                    "method": request.method,
                    "path": request.url.path,
                    "status": response.status_code,
                    "latency_ms": round(latency_ms, 2),
                },
            )

            return response

        except Exception as e:
            latency_ms = (time.time() - start) * 1000

            logger.error(
                "request_failed",
                extra={
                    "request_id": rid,
                    "method": request.method,
                    "path": request.url.path,
                    "error": str(e),
                    "latency_ms": round(latency_ms, 2),
                },
            )
            raise
