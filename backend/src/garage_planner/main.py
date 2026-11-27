from fastapi import FastAPI
from garage_planner.api.routes import garages

app = FastAPI(
    title="Garage Planner API",
    description="API for managing garage operations.",
    version="0.1.0",
)
app.include_router(garages.router)

@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}





