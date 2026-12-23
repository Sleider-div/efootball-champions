import os
import secrets

from fastapi import Request
from fastapi.responses import JSONResponse

ADMIN_KEY = os.environ["ADMIN_KEY"]


async def admin_only(request: Request, call_next):
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        key = request.headers.get("X-Admin-Key", "")
        if not secrets.compare_digest(key.encode(), ADMIN_KEY.encode()):
            return JSONResponse({"detail": "Solo el administrador"}, status_code=401)
    return await call_next(request)
