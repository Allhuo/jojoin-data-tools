from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .config.settings import settings
from .routers import leaderboard, health, auth
import logging
import sys

# 增强日志配置
logger = logging.getLogger("leaderboard-api")
# 确保控制台输出
handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logger.addHandler(handler)
logger.setLevel(logging.DEBUG)  # 设置为DEBUG级别以捕获更多信息

# 创建应用程序 - 禁用自动重定向行为
app = FastAPI(
    title="排行榜API",
    description="用于前端排行榜展示的后端API",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    # 关键配置：禁用尾部斜杠重定向
    redirect_slashes=False
)

# 添加全局请求捕获中间件，记录每个请求的详细信息
@app.middleware("http")
async def log_request_info(request: Request, call_next):
    """记录每个请求的详细信息"""
    # 记录请求信息
    logger.info(f"收到请求: {request.method} {request.url}")
    logger.info(f"客户端IP: {request.client.host}")
    logger.info(f"请求头: {dict(request.headers)}")
    logger.info(f"查询参数: {dict(request.query_params)}")
    
    # 处理请求
    response = await call_next(request)
    
    # 记录响应信息
    logger.info(f"响应状态码: {response.status_code}")
    
    return response

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

# 注册路由
app.include_router(leaderboard.router, prefix=settings.API_PREFIX)
app.include_router(health.router, prefix=settings.API_PREFIX)
app.include_router(auth.router, prefix=settings.API_PREFIX)

# 添加调试路由
@app.get("/debug", include_in_schema=False)
async def debug_route(request: Request):
    """调试端点，获取请求详情"""
    logger.info("调试端点被访问")
    request_info = {
        "url": str(request.url),
        "method": request.method,
        "headers": dict(request.headers),
        "query_params": dict(request.query_params),
        "path_params": request.path_params,
        "client": request.client.host,
        "cookies": request.cookies
    }
    logger.info(f"请求详情: {request_info}")
    return request_info

# 根路径信息
@app.get("/")
async def root():
    """根路径返回API信息"""
    logger.info("根路径被访问")
    return {
        "service": "排行榜API服务",
        "status": "running",
        "environment": settings.APP_ENV,
        "docs": f"{settings.API_PREFIX}/docs" if settings.DEBUG else None,
        "debug_route": "/debug" # 添加调试路由信息
    } 