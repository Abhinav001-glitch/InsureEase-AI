
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.rag import router as rag_router
from app.api.recommendations import router as recommendations_router
from app.api.documents import router as documents_router
from app.api.policy_features import router as policy_features_router

app = FastAPI(
    title="InsureEase AI",
    description="AI-powered Indian Health Insurance Assistant",
    version="0.1.0",
)

app.include_router(policy_features_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routers
app.include_router(rag_router)
app.include_router(recommendations_router)
app.include_router(documents_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to InsureEase AI",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "InsureEase AI Backend",
    }
