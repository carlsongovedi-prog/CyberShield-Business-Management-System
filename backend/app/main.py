from fastapi import FastAPI

from app.api.v1.health import router as health_router
from app.api.v1.database import router as database_router
from app.api.v1.auth import router as auth_router
from app.api.v1.customers import router as customers_router

app = FastAPI(
    title="CyberShield Business Management System",
    description="Business management platform for CyberShield Security Solutions",
    version="1.0.0"
)


app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    database_router,
    prefix="/api/v1",
    tags=["Database"]
)

app.include_router(
    auth_router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)

app.include_router(
    customers_router,
    prefix="/api/v1/customers",
    tags=["Customers"]
)


@app.get("/")
def root():
    return {
        "message": "Welcome to CyberShield Business Management System"
    }
