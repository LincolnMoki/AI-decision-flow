from fastapi import FastAPI

app = FastAPI(
    title="AI Decision Flow API",
    description="AI for building and executing AI-powered workflows.",
    version="0.1.0",
)


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {
        "status": "healthy",
        "service": "ai-decision-flow-api",
    }
