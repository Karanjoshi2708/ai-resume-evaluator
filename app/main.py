from urllib.parse import urlsplit

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.config import ALLOWED_ORIGINS
from app.database import engine
from app.database import Base
from app.rate_limit import limiter
from app.routers.auth import router as auth_router
from app.routers.resume import router as resume_router
import app.models  # Register database tables.


app = FastAPI(
    title="AI Resume Evaluator",
    description="Upload a resume, enter a job description, and receive an AI report.",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
)


@app.middleware("http")
async def csrf_protection(request: Request, call_next):
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        origin = request.headers.get("origin")
        same_origin = False
        if origin:
            parsed_origin = urlsplit(origin)
            same_origin = (
                parsed_origin.scheme == request.url.scheme
                and parsed_origin.netloc == request.url.netloc
            )

        if origin and origin not in ALLOWED_ORIGINS and not same_origin:
            return JSONResponse(status_code=403, content={"detail": "Invalid request origin"})

        if request.url.path.startswith("/resumes") or request.url.path == "/auth/logout":
            cookie_token = request.cookies.get("csrf_token")
            header_token = request.headers.get("x-csrf-token")
            if not cookie_token or cookie_token != header_token:
                return JSONResponse(status_code=403, content={"detail": "Invalid CSRF token"})

    return await call_next(request)


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)


app.include_router(auth_router)
app.include_router(resume_router)

app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
