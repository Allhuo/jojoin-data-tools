import pandas as pd
import sqlite3
import os
import re
from datetime import datetime
import shutil

# 读取Excel文件
df = pd.read_csv('data/海报.csv')

# 重命名列
df.columns = ['UID', '学管老师', '分享日期', '用户上传截图']

# 清洗日期数据
def clean_date(date_str):
    if pd.isna(date_str):
        return None
    
    # 提取数字
    numbers = re.findall(r'\d+', str(date_str))
    if len(numbers) >= 2:
        month, day = map(int, numbers[:2])
    elif len(numbers) == 1:
        month, day = 9, int(numbers[0])
    else:
        return None
    
    # 确保日期有效
    if day > 30:
        day = 30
    
    return datetime(2024, month, day).date()

df['分享日期'] = df['分享日期'].apply(clean_date)

# 创建图片存储文件夹
img_folder = 'extracted_images'
os.makedirs(img_folder, exist_ok=True)

# 处理图片文件
def process_image(img_path, index):
    if pd.isna(img_path):
        return None
    
    # 使用UID和索引创建唯一文件名
    uid = df.loc[index, 'UID']
    file_extension = os.path.splitext(img_path)[1]
    new_file_name = f"{uid}_{index}{file_extension}"
    
    # 复制文件到新文件夹
    new_path = os.path.join(img_folder, new_file_name)
    if os.path.exists(img_path):
        shutil.copy2(img_path, new_path)
        return new_path
    else:
        print(f"警告：文件 {img_path} 不存在")
        return None

# 应用图片处理函数
df['用户上传截图'] = df.apply(lambda row: process_image(row['用户上传截图'], row.name), axis=1)

# 连接到SQLite数据库
conn = sqlite3.connect('user_data.db')
cursor = conn.cursor()

# 创建表
cursor.execute('''
CREATE TABLE IF NOT EXISTS user_posts (
    UID INTEGER,
    学管老师 TEXT,
    分享日期 DATE,
    用户上传截图 TEXT
)
''')

# 插入数据
df.to_sql('user_posts', conn, if_exists='replace', index=False)

# 关闭连接
conn.close()

print("数据清洗和导入完成。")