import requests
import json
import csv
import sqlite3
import os
from datetime import datetime
import logging

# 禁用不安全的HTTPS警告（仅用于调试，不要在生产环境中使用）
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("metabase_referrals.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 数据库路径
SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), 'jojoin_metabase.sqlite')

def download_referrals_csv():
    """从Metabase下载推荐数据CSV"""
    try:
        # URL设置
        base_url = "https://metabase.jojo.kids"
        login_url = f"{base_url}/api/session"
        api_url = f"{base_url}/api/card/226/query/csv"  # 使用卡片ID 226
        
        # 登录凭据
        login_data = {
            "username": "chenjiaxiang",
            "password": "Es7Wya2p1Y",
            "remember": True
        }
        
        # 创建会话
        session = requests.Session()
        
        # 设置通用请求头
        session.headers.update({
            "accept": "application/json",
            "accept-language": "zh-CN,zh;q=0.9",
            "content-type": "application/json",
            "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
            "sec-ch-ua": '"Google Chrome";v="129", "Not=A?Brand";v="8", "Chromium";v="129"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"macOS"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin"
        })
        
        # 登录
        logger.info("正在登录Metabase...")
        response = session.post(login_url, json=login_data, verify=False)
        if response.status_code != 200:
            logger.error(f"登录失败: {response.status_code} - {response.text}")
            raise Exception("登录失败")
        
        session_data = response.json()
        session.headers.update({"X-Metabase-Session": session_data['id']})
        
        # 设置下载CSV的参数和数据
        params = {"format_rows": "true"}
        data = {"parameters": []}
        
        # 发送API请求下载CSV
        logger.info(f"正在从 {api_url} 下载推荐数据...")
        response = session.post(api_url, params=params, json=data, verify=False)
        if response.status_code != 200:
            logger.error(f"下载CSV失败: {response.status_code} - {response.text}")
            raise Exception("下载CSV失败")
        
        # 生成临时CSV文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = f"temp_referrals_data_{timestamp}.csv"
        
        # 保存CSV文件
        with open(csv_filename, 'wb') as file:
            file.write(response.content)
        
        logger.info(f"推荐数据CSV文件已成功下载并保存为临时文件 {csv_filename}")
        return csv_filename
    except Exception as e:
        logger.error(f"下载推荐数据CSV文件失败: {str(e)}")
        raise

def download_card20_csv():
    """从Metabase卡片ID 20下载数据CSV"""
    try:
        # URL设置
        base_url = "https://metabase.jojo.kids"
        login_url = f"{base_url}/api/session"
        api_url = f"{base_url}/api/card/20/query/csv"  # 使用卡片ID 20
        
        # 登录凭据
        login_data = {
            "username": "chenjiaxiang",
            "password": "Es7Wya2p1Y",
            "remember": True
        }
        
        # 创建会话
        session = requests.Session()
        
        # 设置通用请求头
        session.headers.update({
            "accept": "application/json",
            "accept-language": "zh-CN,zh;q=0.9",
            "content-type": "application/json",
            "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
            "sec-ch-ua": '"Google Chrome";v="129", "Not=A?Brand";v="8", "Chromium";v="129"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"macOS"',
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin"
        })
        
        # 登录
        logger.info("正在登录Metabase...")
        response = session.post(login_url, json=login_data, verify=False)
        if response.status_code != 200:
            logger.error(f"登录失败: {response.status_code} - {response.text}")
            raise Exception("登录失败")
        
        session_data = response.json()
        session.headers.update({"X-Metabase-Session": session_data['id']})
        
        # 设置下载CSV的参数和数据
        params = {"format_rows": "true"}
        data = {"parameters": []}
        
        # 发送API请求下载CSV
        logger.info(f"正在从 {api_url} 下载卡片20数据...")
        response = session.post(api_url, params=params, json=data, verify=False)
        if response.status_code != 200:
            logger.error(f"下载CSV失败: {response.status_code} - {response.text}")
            raise Exception("下载CSV失败")
        
        # 生成临时CSV文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = f"temp_card20_data_{timestamp}.csv"
        
        # 保存CSV文件
        with open(csv_filename, 'wb') as file:
            file.write(response.content)
        
        logger.info(f"卡片20数据CSV文件已成功下载并保存为临时文件 {csv_filename}")
        return csv_filename
    except Exception as e:
        logger.error(f"下载卡片20数据CSV文件失败: {str(e)}")
        raise

def update_referrals_table(csv_file, sqlite_file=SQLITE_DB_PATH, table_name="referrals_data"):
    """将CSV文件中的推荐数据导入到SQLite数据库"""
    try:
        logger.info(f"开始更新SQLite数据库 {sqlite_file} 中的 {table_name} 表...")
        
        # 连接到SQLite数据库
        conn = sqlite3.connect(sqlite_file)
        cursor = conn.cursor()
        
        # 如果表已存在，则删除
        cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
        logger.info(f"已删除旧的 {table_name} 表")
        
        # 读取CSV文件
        with open(csv_file, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            headers = next(csv_reader)  # 获取第一行作为列名
            
            # 创建新表
            headers_sql = [f'"{header}" TEXT' for header in headers]
            create_table_sql = f'''CREATE TABLE {table_name} ({', '.join(headers_sql)})'''
            cursor.execute(create_table_sql)
            logger.info(f"已创建新的 {table_name} 表，包含 {len(headers)} 列")
            
            # 准备数据批量插入
            data_rows = list(csv_reader)
            
            # 插入数据
            insert_sql = f'''INSERT INTO {table_name} VALUES ({','.join(['?' for _ in headers])})'''
            cursor.executemany(insert_sql, data_rows)
            
            logger.info(f"已向 {table_name} 表导入 {len(data_rows)} 条记录")
        
        # 提交更改并关闭连接
        conn.commit()
        conn.close()
        
        logger.info(f"推荐数据已成功更新到 {sqlite_file} 的 {table_name} 表中")
    except Exception as e:
        logger.error(f"更新推荐数据表失败: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        raise

def update_card20_table(csv_file, sqlite_file=SQLITE_DB_PATH, table_name="metabase_data_new"):
    """将CSV文件中的卡片20数据导入到SQLite数据库的新表"""
    try:
        logger.info(f"开始更新SQLite数据库 {sqlite_file} 中的 {table_name} 表...")
        
        # 连接到SQLite数据库
        conn = sqlite3.connect(sqlite_file)
        cursor = conn.cursor()
        
        # 如果表已存在，则删除
        cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
        logger.info(f"已删除旧的 {table_name} 表")
        
        # 读取CSV文件
        with open(csv_file, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            headers = next(csv_reader)  # 获取第一行作为列名
            
            # 创建新表
            headers_sql = [f'"{header}" TEXT' for header in headers]
            create_table_sql = f'''CREATE TABLE {table_name} ({', '.join(headers_sql)})'''
            cursor.execute(create_table_sql)
            logger.info(f"已创建新的 {table_name} 表，包含 {len(headers)} 列")
            
            # 准备数据批量插入
            data_rows = list(csv_reader)
            
            # 插入数据
            insert_sql = f'''INSERT INTO {table_name} VALUES ({','.join(['?' for _ in headers])})'''
            cursor.executemany(insert_sql, data_rows)
            
            logger.info(f"已向 {table_name} 表导入 {len(data_rows)} 条记录")
        
        # 提交更改并关闭连接
        conn.commit()
        conn.close()
        
        logger.info(f"卡片20数据已成功更新到 {sqlite_file} 的 {table_name} 表中")
    except Exception as e:
        logger.error(f"更新卡片20数据表失败: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        raise

def main():
    try:
        # 下载卡片226的CSV文件（原有推荐数据）
        csv_file = download_referrals_csv()
        # 更新SQLite数据库的referrals_data表
        update_referrals_table(csv_file)
        # 删除临时CSV文件
        os.remove(csv_file)
        logger.info(f"临时CSV文件 {csv_file} 已删除")
        
        # 下载卡片20的CSV文件（新数据源）
        card20_csv_file = download_card20_csv()
        # 更新SQLite数据库的metabase_data_new表
        update_card20_table(card20_csv_file)
        # 删除临时CSV文件
        os.remove(card20_csv_file)
        logger.info(f"临时CSV文件 {card20_csv_file} 已删除")
        
        logger.info("数据更新完成")
        return True
    except Exception as e:
        logger.error(f"数据更新过程中发生错误: {str(e)}")
        return False

if __name__ == "__main__":
    main() 