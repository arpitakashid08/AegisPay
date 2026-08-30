from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.fraud import router as fraud_router
from routes.transactions import router as transactions_router
from routes.campaigns import router as campaigns_router


app = FastAPI(
    title="AegisPay API",
    description="AI-powered real-time fraud detection and coordinated fraud intelligence platform.",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# ROUTES
# ============================================================

app.include_router(fraud_router)
app.include_router(transactions_router)
app.include_router(campaigns_router)


# ============================================================
# HEALTH
# ============================================================

@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "AegisPay API"
    }