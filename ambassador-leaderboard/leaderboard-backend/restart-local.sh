#!/bin/bash

echo "===== 停止现有容器 ====="
docker-compose -f docker-compose.local.yml down

echo "===== 重新构建镜像 ====="
docker-compose -f docker-compose.local.yml build --no-cache

echo "===== 启动容器 ====="
docker-compose -f docker-compose.local.yml up -d

echo "===== 等待服务启动 ====="
sleep 3

echo "===== 容器状态 ====="
docker-compose -f docker-compose.local.yml ps

echo "===== 最新日志 ====="
docker-compose -f docker-compose.local.yml logs --tail=50

echo "===== 服务信息 ====="
echo "API服务运行在: http://localhost:8055"
echo "API文档: http://localhost:8055/api/v1/docs"

echo "===== 查看实时日志 ====="
echo "要查看实时日志，请运行: docker-compose -f docker-compose.local.yml logs -f" 