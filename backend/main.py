from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import init_db
from scheduler import start_scheduler
from routers.api import router

app = FastAPI(title="台股新聞追蹤器", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 正式上線改成你的前端網域
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.on_event("startup")
async def on_startup():
    init_db()
    start_scheduler()


@app.get("/")
def root():
    return {"message": "台股新聞追蹤器 API 啟動中 🚀"}
