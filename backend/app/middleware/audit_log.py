"""
Phase 2 — minimal audit logging middleware. Logs who called what, when, and
the response status, to a rotating local file. Swap the FileHandler for a
proper log sink (Azure Monitor, CloudWatch, etc.) at deployment time — the
logging call sites don't need to change.
"""
import logging
import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

logger = logging.getLogger("ubuntuai.audit")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.FileHandler("audit.log")
    handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
    logger.addHandler(handler)


class AuditLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        duration_ms = round((time.time() - start) * 1000, 1)

        # Don't log request/response bodies — avoid persisting personal data
        # beyond what's needed for an access audit trail (POPIA-aware).
        logger.info(
            f'{request.client.host if request.client else "-"} '
            f'"{request.method} {request.url.path}" {response.status_code} {duration_ms}ms'
        )
        return response
