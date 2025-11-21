#!/bin/bash

# 设置变量
APP_DIR=$(dirname "$0")
DOCKER_COMPOSE_FILE="docker-compose.local.yml"

# 确保在正确的目录中
cd "$APP_DIR" || exit 1

# 显示欢迎信息
echo "=========================================="
echo "    排行榜API服务 - 本地测试环境部署脚本"
echo "=========================================="
echo

# 检查Docker是否已安装
if ! command -v docker &> /dev/null; then
    echo "错误: Docker未安装。请先安装Docker。"
    exit 1
fi

# 检查Docker Compose是否已安装
if ! command -v docker-compose &> /dev/null; then
    echo "错误: Docker Compose未安装。请先安装Docker Compose。"
    exit 1
fi

# 构建并启动容器
echo "正在构建并启动本地测试环境Docker容器..."
docker-compose -f "$DOCKER_COMPOSE_FILE" down
docker-compose -f "$DOCKER_COMPOSE_FILE" build --no-cache
docker-compose -f "$DOCKER_COMPOSE_FILE" up -d

# 检查容器是否成功启动
if [ $? -eq 0 ]; then
    echo "本地测试环境容器启动成功！"
    echo "API服务运行在: http://localhost:8055"
    echo "API文档: http://localhost:8055/api/v1/docs"
else
    echo "错误: 容器启动失败。请检查日志获取更多信息。"
    docker-compose -f "$DOCKER_COMPOSE_FILE" logs
    exit 1
fi

# 显示容器状态
echo
echo "容器状态:"
docker-compose -f "$DOCKER_COMPOSE_FILE" ps

echo
echo "本地测试环境启动完成!开发调试工作开始~" 