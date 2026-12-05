from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
import logfire



logfire.configure(
    service_name=settings.logfire_service_name,
    environment=settings.environment,
    send_to_logfire="if-token-present",
)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Multi-Tenant RAG"
)

logfire.instrument_fastapi(app)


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
