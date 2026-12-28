import os


SECRET_KEY = os.getenv("JWT_SECRET", "change-this-secret-before-production")
ACCESS_TOKEN_MINUTES = int(os.getenv("ACCESS_TOKEN_MINUTES", "60"))
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "10"))
ALLOWED_ORIGINS = [
    item.strip()
    for item in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:8000,http://127.0.0.1:8000",
    ).split(",")
    if item.strip()
]

# Always allow both common local URLs. Production environments should replace
# these with their real frontend domain by setting CORS_ORIGINS.
for local_origin in (
    "http://localhost:8000",
    "http://127.0.0.1:8000",
):
    if local_origin not in ALLOWED_ORIGINS:
        ALLOWED_ORIGINS.append(local_origin)
