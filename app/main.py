from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.openapi.utils import get_openapi
from app.config import settings
from app.database import init_db, close_db
from app.routers import auth, templates, data, excel, files
from app.utils.logger import logger, log_error
from app.exceptions import ExcelGenException

tags_metadata = [
    {
        "name": "Authentication",
        "description": "User authentication and authorization endpoints. Register new users and obtain access tokens.",
    },
    {
        "name": "Templates",
        "description": "Manage Excel templates. Create, read, update, and delete template definitions with columns, formulas, and summary rows.",
    },
    {
        "name": "Data",
        "description": "Upload and manage data for templates. Validate data against template schemas before generation.",
    },
    {
        "name": "Excel",
        "description": "Generate Excel files from templates and data. Preview Excel data as JSON before generation.",
    },
    {
        "name": "Files",
        "description": "List and download generated Excel files. Track file generation status.",
    },
]

# Create FastAPI app
app = FastAPI(
    title="ExcelGen Pro API",
    description="""
    ## ExcelGen Pro - Excel Template Management and Generation API
    
    A comprehensive SaaS backend for managing Excel templates and generating Excel files dynamically.
    
    ### Features
    
    * **Template Management**: Create and manage Excel templates with custom columns, formulas, and summary rows
    * **Data Upload**: Upload bulk data that conforms to template schemas
    * **Excel Generation**: Generate Excel files from templates and data with formulas and formatting
    * **File Management**: Download and manage generated Excel files
    
    ### Authentication
    
    Most endpoints require authentication. Register a user and obtain an access token using the `/auth/login` endpoint.
    Include the token in the Authorization header as: `Bearer <token>`
    
    ### API Version
    
    Current API version: **v1**
    
    Base URL: `/api/v1`
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    tags=tags_metadata,
    contact={
        "name": "ExcelGen Pro Support",
        "email": "support@excelgenpro.com",
    },
    license_info={
        "name": "MIT",
    },
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# Include routers
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(templates.router, prefix=settings.api_v1_prefix)
app.include_router(data.router, prefix=settings.api_v1_prefix)
app.include_router(excel.router, prefix=settings.api_v1_prefix)
app.include_router(files.router, prefix=settings.api_v1_prefix)


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
        tags=app.openapi_tags,
    )
    openapi_schema["info"]["x-logo"] = {
        "url": "https://fastapi.tiangolo.com/img/logo-margin/logo-teal.png"
    }
    openapi_schema["components"]["securitySchemes"] = {
        "BearerAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter JWT token obtained from /api/v1/auth/login endpoint. Format: Bearer <token>"
        }
    }
    openapi_schema["servers"] = [
        {
            "url": "http://localhost:8000",
            "description": "Development server"
        },
        {
            "url": "https://api.excelgenpro.com",
            "description": "Production server"
        }
    ]
    for path, path_item in openapi_schema.get("paths", {}).items():
        for method, operation in path_item.items():
            if method in ["get", "post", "put", "delete", "patch"]:
                if path not in ["/", "/health", "/api/v1/auth/register", "/api/v1/auth/login"]:
                    if "security" not in operation:
                        operation["security"] = [{"BearerAuth": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# Global exception handler
@app.exception_handler(ExcelGenException)
async def excelgen_exception_handler(request: Request, exc: ExcelGenException):
    """Handle custom ExcelGen exceptions"""
    log_error(exc, {"path": request.url.path, "method": request.method})
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    log_error(exc, {"path": request.url.path, "method": request.method})
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.debug else "An error occurred"
        }
    )


# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize database connection on startup"""
    import os
    from pathlib import Path
    
    project_root = Path(__file__).parent.parent
    banner_path = project_root / "banner.txt"
    
    if banner_path.exists():
        with open(banner_path, "r", encoding="utf-8") as f:
            banner = f.read()
            print("\n" + banner + "\n")
    
    logger.info("Starting ExcelGen Pro API...")
    await init_db()
    logger.info("ExcelGen Pro API started successfully")


# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Close database connection on shutdown"""
    logger.info("Shutting down ExcelGen Pro API...")
    await close_db()
    logger.info("ExcelGen Pro API shut down")


# Health check endpoint
@app.get(
    "/health",
    tags=["Health"],
    summary="Health Check",
    description="Check if the API is running and healthy",
    response_description="Returns the health status of the API"
)
async def health_check():
    """
    Health check endpoint to verify API status.
    
    Returns:
        - **status**: Health status (healthy/unhealthy)
        - **service**: Service name
    """
    return {"status": "healthy", "service": "ExcelGen Pro API"}


# Root endpoint
@app.get(
    "/",
    tags=["Root"],
    summary="API Root",
    description="Welcome endpoint with API information and documentation links"
)
async def root():
    """
    Root endpoint providing API information.
    
    Returns:
        - **message**: Welcome message
        - **version**: API version
        - **docs**: Link to Swagger documentation
    """
    return {
        "message": "Welcome to ExcelGen Pro API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json"
    }

