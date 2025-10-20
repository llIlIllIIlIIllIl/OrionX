"""
OrionX FastAPI 主应用
Main FastAPI Application
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from loguru import logger

from backend.core.config import settings
from backend.core.error_handler import error_handler
from backend.routers import ofac, screening, sdn, system, performance, backup, audit, auth, cache
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from src.modules.ofac_workflow import OFACWorkflow
from typing import Optional

# 创建 FastAPI 应用
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="OrionX 反洗钱合规管理系统 RESTful API",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_credentials,
    allow_methods=settings.cors_methods,
    allow_headers=settings.cors_headers,
)

# 定时任务调度器（Py3.9 使用 Optional 而非 | 语法）
_scheduler: Optional[BackgroundScheduler] = None

def _run_ofac_import_job():
    try:
        logger.info("🔄 Running scheduled OFAC import...")
        wf = OFACWorkflow()
        res = wf.run_full_workflow(validate_xsd=True)
        if res.get('status') == 'success':
            logger.info("✅ Scheduled OFAC import completed")
        else:
            logger.error(f"❌ Scheduled OFAC import failed: {res}")
    except Exception as e:
        logger.error(f"❌ Scheduled job exception: {e}")

# 注册路由
app.include_router(ofac.router, prefix=settings.api_prefix)
app.include_router(screening.router, prefix=settings.api_prefix)
app.include_router(sdn.router, prefix=settings.api_prefix)
app.include_router(system.router, prefix=settings.api_prefix)
app.include_router(performance.router, prefix=settings.api_prefix)
app.include_router(backup.router, prefix=settings.api_prefix)
app.include_router(audit.router, prefix=settings.api_prefix)
app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(cache.router, prefix=settings.api_prefix)

# 注册错误处理器
error_handler.register_handlers(app)


@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info("=" * 80)
    # 启动APScheduler（每日03:30 UTC）
    global _scheduler
    if _scheduler is None:
        # 北京时间 (Asia/Shanghai) 每日 09:00 执行
        _scheduler = BackgroundScheduler(timezone="Asia/Shanghai")
        _scheduler.add_job(_run_ofac_import_job, CronTrigger(hour=9, minute=0, timezone="Asia/Shanghai"))
        _scheduler.start()
        logger.info("✅ APScheduler started: OFAC daily import at 09:00 Asia/Shanghai")
    logger.info(f"🚀 {settings.api_title} v{settings.api_version} 启动中...")
    logger.info(f"📍 服务地址: http://{settings.host}:{settings.port}")
    logger.info(f"📚 API 文档: http://{settings.host}:{settings.port}/docs")
    logger.info(f"🔧 环境: {'开发' if settings.debug else '生产'}")
    logger.info("=" * 80)


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info("🛑 应用关闭中...")
    
    # 关闭数据库连接
    from backend.database.connection import db_manager
    db_manager.close_all_connections()
    # 关闭调度器
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
    
    logger.info("✅ 应用已安全关闭")


@app.get("/", include_in_schema=False)
async def root():
    """根路径重定向到 API 文档"""
    return RedirectResponse(url="/docs")


@app.get("/api", include_in_schema=False)
async def api_root():
    """API 根路径"""
    return {
        "name": settings.api_title,
        "version": settings.api_version,
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json"
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "backend.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.reload,
        log_level=settings.log_level.lower()
    )

