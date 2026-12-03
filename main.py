from fastapi import FastAPI , Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.database import Base, engine
from app.routes import note as note_router
from app.routes import auth as user_router

from app.core.exceptions import CustomException

app = FastAPI()

@app.exception_handler(CustomException)
async def custom_exception_handler(request: Request, exc: CustomException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.message
        }
    )
# Check database connectivity during startup
@app.on_event("startup")
def startup_event():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        print("✅ MySQL database connectivity successful!")

        Base.metadata.create_all(bind=engine)

    except Exception as e:
        print(f"❌ MySQL database connection failed: {e}")
        raise
@app.get("/test-error")
def test_error():
    raise CustomException("Note not found", 404)
app.include_router(note_router.router, prefix="/api", tags=["notes"])
app.include_router(user_router.router, prefix="/api/auth", tags=["Authentication"])