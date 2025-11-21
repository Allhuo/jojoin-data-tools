import os
from pydantic_settings import BaseSettings
from typing import Optional
import logging

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
)
logger = logging.getLogger("leaderboard-api")

class Settings(BaseSettings):
    # 环境配置
    APP_ENV: str = os.getenv("APP_ENV", "development")  # development 或 production
    
    # MySQL 配置
    MYSQL_HOST: str = os.getenv("MYSQL_HOST", "172.30.134.21")  # 默认使用远程IP
    MYSQL_PORT: int = int(os.getenv("MYSQL_PORT", "3306"))
    MYSQL_USER: str = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD: Optional[str] = None
    
    # API 配置
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() in ("true", "1", "t")
    
    # CORS 配置
    CORS_ORIGINS: list = ["*"]
    
    # 微信授权配置
    WECHAT_AUTH_API_BASE: str = os.getenv("WECHAT_AUTH_API_BASE", "https://wechat.jojoin.us/api/v1")
    WECHAT_AUTH_APP_ID: str = os.getenv("WECHAT_AUTH_APP_ID", "leaderboard")
    WECHAT_AUTH_SECRET: str = os.getenv("WECHAT_AUTH_SECRET", "ny2VZF8EUQoyAERMmu2VmWuc")
    WECHAT_AUTH_REDIRECT_URI: str = os.getenv("WECHAT_AUTH_REDIRECT_URI", "https://wechat.jojoin.us/api/v1/wechat/callback")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # 根据环境设置不同的默认密码，但都使用同一个正确的密码
        if not self.MYSQL_PASSWORD:
            self.MYSQL_PASSWORD = "ePrNYw8sLP5XEpnj"
                
        # 记录配置信息
        self.log_config()
                
    def log_config(self):
        """记录配置信息"""
        logger.info(f"应用环境: {self.APP_ENV}")
        logger.info(f"MySQL主机: {self.MYSQL_HOST}")
        logger.info(f"MySQL端口: {self.MYSQL_PORT}")
        logger.info(f"MySQL用户: {self.MYSQL_USER}")
        logger.info(f"调试模式: {self.DEBUG}")
        logger.info(f"微信授权API基础URL: {self.WECHAT_AUTH_API_BASE}")
        logger.info(f"微信授权应用ID: {self.WECHAT_AUTH_APP_ID}")

settings = Settings() 