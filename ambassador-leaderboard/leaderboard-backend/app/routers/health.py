from fastapi import APIRouter, Request
from ..models.schemas import HealthCheckResponse
from ..config.settings import settings
import socket
import platform
import logging
import os

# 获取日志记录器
logger = logging.getLogger("leaderboard-api")

router = APIRouter(
    prefix="/health",
    tags=["health"],
)

@router.get("", response_model=HealthCheckResponse)
async def health_check(request: Request):
    """系统健康检查"""
    logger.info(f"健康检查请求 - URL: {request.url}")
    logger.info(f"健康检查请求 - 方法: {request.method}")
    logger.info(f"健康检查请求 - 头信息: {dict(request.headers)}")
    logger.info(f"健康检查请求 - 客户端IP: {request.client.host}")
    
    response = HealthCheckResponse(
        status="ok",
        environment=settings.APP_ENV,
        version="1.0.0"
    )
    
    logger.info(f"健康检查请求 - 响应: {response}")
    return response

@router.get("/debug")
async def debug_info(request: Request):
    """返回系统调试信息，用于诊断问题"""
    # 获取容器IP
    def get_container_ip():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception as e:
            return f"无法获取IP: {str(e)}"
            
    # 检查MySql连接
    def check_mysql_connection():
        try:
            host = settings.MYSQL_HOST
            ip = socket.gethostbyname(host)
            return f"主机 {host} 解析为 {ip}"
        except Exception as e:
            return f"无法解析主机 {host}: {str(e)}"
    
    # 收集系统信息
    system_info = {
        "container_ip": get_container_ip(),
        "hostname": socket.gethostname(),
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "request_client": request.client.host,
        "request_headers": dict(request.headers),
        "request_url": str(request.url),
        "mysql_connection": check_mysql_connection(),
        "environment_vars": {k: v for k, v in os.environ.items() if not k.lower().startswith(('mysql_password', 'secret', 'token', 'key'))}
    }
    
    logger.info(f"调试信息请求 - 客户端IP: {request.client.host}")
    
    return {
        "status": "ok",
        "debug_info": system_info
    } 