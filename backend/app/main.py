from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.categories import router as categories_router
from app.routes.transactions import router as transactions_router
from app.routes.analytics import router as analytics_router
from app.routes.budgets import router as budgets_router
from app.routes.imports import router as import_router

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(categories_router)
app.include_router(transactions_router)
app.include_router(analytics_router)
app.include_router(budgets_router)
app.include_router(import_router)



