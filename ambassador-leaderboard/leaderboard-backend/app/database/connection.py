from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from ..config.settings import settings
import urllib.parse
import pymysql
import socket
import logging

# 获取日志记录器
logger = logging.getLogger("leaderboard-api")

# 获取当前容器IP地址
def get_container_ip():
    try:
        # 通过连接一个公共的DNS服务器（如8.8.8.8），获取本地IP地址
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception as e:
        logger.error(f"获取容器IP地址失败: {str(e)}")
        return "未知"

# 记录容器网络信息
container_ip = get_container_ip()
logger.info(f"容器IP地址: {container_ip}")

# 检查host.docker.internal是否可达
def check_host_docker_internal():
    try:
        ip = socket.gethostbyname("host.docker.internal")
        logger.info(f"host.docker.internal解析为: {ip}")
        
        # 尝试ping
        try:
            socket.create_connection((ip, 3306), timeout=2)
            logger.info(f"成功连接到 {ip}:3306")
            return True
        except Exception as e:
            logger.error(f"无法连接到 {ip}:3306: {str(e)}")
            return False
    except Exception as e:
        logger.error(f"无法解析host.docker.internal: {str(e)}")
        return False

# 检查主机连接
check_host_docker_internal()

# 处理密码中的特殊字符
encoded_password = urllib.parse.quote_plus(settings.MYSQL_PASSWORD)

# 打印连接信息 (不包含完整密码)
logger.info(f"数据库连接信息: 用户={settings.MYSQL_USER}, 主机={settings.MYSQL_HOST}, 端口={settings.MYSQL_PORT}")

# 测试直接的数据库连接
try:
    logger.info(f"尝试直接连接MySQL...")
    connection = pymysql.connect(
        host=settings.MYSQL_HOST,
        port=settings.MYSQL_PORT,
        user=settings.MYSQL_USER,
        password=settings.MYSQL_PASSWORD,
        database="jojoin_database_new",
        connect_timeout=5
    )
    logger.info("直接连接MySQL成功!")
    connection.close()
except Exception as e:
    logger.error(f"直接连接MySQL失败: {str(e)}")

# 创建SQLAlchemy连接URL
def create_connection_url(database_name):
    """创建数据库连接URL"""
    return f"mysql+pymysql://{settings.MYSQL_USER}:{encoded_password}@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{database_name}"

# 创建引擎
def create_db_engine(database_name):
    """创建数据库引擎"""
    connection_url = create_connection_url(database_name)
    logger.info(f"为数据库 '{database_name}' 创建引擎")
    engine = create_engine(
        connection_url,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_recycle=3600,
        connect_args={"connect_timeout": 10}
    )
    return engine

# 创建jojoin_database的引擎
jojoin_engine = create_db_engine("jojoin_database_new")
JojoinSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=jojoin_engine)
JojoinBase = declarative_base()

# 创建test_my的引擎
testmy_engine = create_db_engine("test_my")
TestMySessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=testmy_engine)
TestMyBase = declarative_base()

# 依赖项
def get_jojoin_db():
    """获取jojoin_database数据库会话"""
    db = JojoinSessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_testmy_db():
    """获取test_my数据库会话"""
    db = TestMySessionLocal()
    try:
        yield db
    finally:
        db.close() 