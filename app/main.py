from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.core.logger import logger
from app.db.base import Base
from app.db.session import engine
from app.db.models import *

app = FastAPI(
    title="AI-Driven SDLC Automation System",
    description="Automated SDLC flow generation from Figma designs",
    version="1.0.0"
)

@app.on_event("startup")
async def startup_event():
    # Create database tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "AI-Driven SDLC Automation System"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "figma-flow-api"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)