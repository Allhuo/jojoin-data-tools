# Jojoin Data Tools

教育机构数据处理和分析工具集合

## 📁 项目结构

### `metabase-referrals/`
转介绍数据处理和 Metabase 集成
- **技术栈**: Python + FastAPI + SQLite
- **功能**:
  - 转介绍数据处理和调度
  - Metabase 数据同步
  - 数据看板展示
- **启动**: `python metabase_referrals.py`

### `upload-data-cleaner/`
上传记录数据清洗工具
- **技术栈**: Python + Flask + SQLite
- **功能**:
  - LP 上传截图数据清洗
  - UID 与 LP 映射管理
  - 自动赠课逻辑处理
- **启动**: `python app.py`

### `sales-dashboard/`
销售数据看板
- **技术栈**: Python + FastAPI + React
- **功能**:
  - 销售数据统计和可视化
  - 实时数据监控
- **前端**: `cd frontend && npm run dev`
- **后端**: `cd backend && python main.py`

### `data-requirements/`
数据需求处理脚本
- **技术栈**: Python
- **功能**: 豌豆渠道用户数据处理
  - 退费数据处理
  - 用户数据转换

### `ambassador-leaderboard/`
大使推荐排行榜
- **技术栈**: Python + Node.js
- **功能**:
  - 邀请排行榜
  - 数据库主从同步
  - Lucky Wheel 抽奖集成

## 🔧 通用依赖

- Python 3.8+
- Node.js 16+
- MySQL 8.0+ 或 SQLite

## 📝 注意事项

1. **数据库文件**: 所有 `.db`、`.sqlite`、`.sql` 文件已被 `.gitignore` 排除
2. **环境变量**: 每个项目需要配置对应的 `.env` 文件
3. **数据备份**: 重要数据请单独备份，不包含在此仓库中

## 📊 数据文件位置

数据库和 Excel 文件需要单独管理，建议存放在:
- 云存储 (OSS/七牛云)
- 外部硬盘
- 专门的数据备份目录

## 🚀 快速开始

每个子项目都包含独立的 README 或文档，请参阅各项目目录。
