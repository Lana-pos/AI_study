# app/main.py
from dotenv import load_dotenv
from fastapi import FastAPI
from app.routers.assistant import router
from app.services.database import reset_database

load_dotenv()

# Initialize database on startup
reset_database()

app = FastAPI(
    title="Personal Study Agent",
    description="AI-powered personal tutor for learning",
    version="1.0.0",
)
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Personal Study Agent",
        "version": "1.0.0",
        "endpoints": {
            "welcome": "GET /assistant/welcome",
            "chat": "POST /assistant/chat",
            "explain": "POST /assistant/explain",
            "flashcards": "POST /assistant/flashcards",
            "quiz": "POST /assistant/quiz",
            "submit_quiz": "POST /assistant/quiz/submit",
            "progress": "GET /assistant/progress",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

