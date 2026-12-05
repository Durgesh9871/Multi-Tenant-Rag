from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Multi-Tenant RAG"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "Multi-Tenant RAG API"}
