#!/bin/bash

# 切换到项目根目录
cd /Users/jojo/程序/上传记录数据清洗

# 激活虚拟环境 - 修正路径
source ./.venv/bin/activate

# 安装必要的依赖（如果缺少）
pip install requests schedule

# 运行Python脚本
cd uid_lp_mapping
python app.py

# 如果脚本异常退出，记录日志
if [ $? -ne 0 ]; then
    echo "$(date): 脚本异常退出，退出码: $?" >> ../error.log
fi 