# 推荐排行榜后端API

本项目是为推荐排行榜前端提供数据的后端API服务。

## 技术栈

- Python 3.9+
- FastAPI
- SQLAlchemy
- MySQL
- Docker

## 项目结构

```
leaderboard-backend/
├── app/                    # 应用程序代码
│   ├── config/             # 配置文件
│   ├── database/           # 数据库连接
│   ├── models/             # 数据模型
│   ├── routers/            # API路由
│   └── main.py             # 应用入口
├── Dockerfile              # Docker构建文件
├── docker-compose.yml      # 生产环境Docker Compose配置
├── docker-compose.local.yml # 本地测试环境Docker Compose配置
├── requirements.txt        # 项目依赖
└── README.md               # 项目说明
```

## 本地开发

### 安装依赖

```bash
pip install -r requirements.txt
```

### 运行应用

```bash
cd leaderboard-backend
uvicorn app.main:app --reload
```

应用将在 http://localhost:8055 运行，API文档在 http://localhost:8055/docs

## Docker部署

### 本地测试环境

```bash
docker-compose -f docker-compose.local.yml up -d
```

### 生产环境

```bash
docker-compose up -d
```

## API接口

### 获取排行榜数据

```
GET /api/v1/leaderboard?month=YYYY-MM&current_uid=xxx
```

参数：
- `month`: 查询月份，格式为YYYY-MM，如2023-11。可选，默认为当前月份。
- `current_uid`: 当前用户ID。可选。

### 健康检查

```
GET /api/v1/health
```

## 配置

服务可以通过环境变量进行配置：

- `APP_ENV`: 环境设置 (development/production)
- `MYSQL_HOST`: MySQL主机地址
- `MYSQL_PORT`: MySQL端口
- `MYSQL_USER`: MySQL用户名
- `MYSQL_PASSWORD`: MySQL密码
- `DEBUG`: 是否启用调试模式 (True/False)

## 注意事项

- 在Docker中使用`host.docker.internal`连接宿主机MySQL
- 确保MySQL用户有足够的权限访问相应的数据库

API将在 http://localhost:8055 运行，文档在 http://localhost:8055/api/v1/docs (调试模式下可用)。 