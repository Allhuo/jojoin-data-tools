import csv
import sqlite3
import requests
import json
import time
import os
from datetime import datetime

# Token文件路径
TOKEN_INFO_FILE = os.path.join(os.path.dirname(__file__), "token_info.json")

def reset_table(conn):
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS LP_UID_Mapping")
    cursor.execute("""
        CREATE TABLE LP_UID_Mapping (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid INTEGER NOT NULL,
            teacher_name TEXT
        )
    """)
    cursor.execute("CREATE UNIQUE INDEX idx_uid ON LP_UID_Mapping(uid)")
    conn.commit()

def process_csv(conn, file_path):
    # 使用字典来确保每个UID只保留第一条记录
    uid_data = {}

    with open(file_path, 'r', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        next(reader)  # 跳过标题行
        next(reader)  # 跳过第二行

        for row in reader:
            uid = int(row[1]) if row[1].isdigit() else None  # 第2列是UID
            teacher_name = row[9] if len(row) > 9 and row[9] else None  # 第9列是学管老师名字

            # 只有当UID有效且该UID尚未记录时才添加
            if uid is not None and uid not in uid_data:
                uid_data[uid] = teacher_name

    if uid_data:  # 确保有数据才执行插入
        cursor = conn.cursor()
        # SQLite参数占位符使用?而不是:name
        cursor.executemany(
            "INSERT INTO LP_UID_Mapping (uid, teacher_name) VALUES (?, ?)",
            [(uid, name) for uid, name in uid_data.items()]
        )
        conn.commit()

def fetch_new_token():
    """使用HTTP请求登录并获取新的Token"""
    login_url = "https://admin.jojo.kids/api/oagw/login/account_password"
    headers = {
        "accept": "application/json",
        "applicationkey": "JOJO_GARDEN",
        "content-type": "application/json;charset=UTF-8",
        "priority": "u=1, i",
        "resourcekey": "undefined",
    }
    login_data = {
        "account": "chenjiaxiang",
        "password": "Es7Wya2p1Y",
        "type": "account"
    }
    
    response = requests.post(login_url, headers=headers, json=login_data)
    if response.status_code == 200:
        json_response = response.json()
        if json_response.get('status') == 'OK':
            return json_response.get('data')
    raise Exception("获取token失败")

def get_token():
    """获取当前可用的Token"""
    try:
        with open(TOKEN_INFO_FILE, 'r') as f:
            token_info = json.load(f)
            if time.time() - token_info["timestamp"] < 18 * 60 * 60:  # 18小时内有效
                return token_info["token"]
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    
    token = fetch_new_token()
    os.makedirs(os.path.dirname(TOKEN_INFO_FILE), exist_ok=True)
    with open(TOKEN_INFO_FILE, 'w') as f:
        json.dump({"token": token, "timestamp": time.time()}, f)
    return token

def fetch_uid_lp_data():
    """从API获取UID和LP的对应关系"""
    token = get_token()
    url = "https://admin.jojo.kids/admin-api/cashback/api/ae/official/user/record"
    headers = {
        "accept": "application/json",
        "accept-language": "zh-CN,zh;q=0.9,en;q=0.8",
        "applicationkey": "edu",
        "content-type": "application/json;charset=UTF-8",
        "priority": "u=1, i",
        "resourcekey": "USER_MANAGEMENT:LIVE_CLASS_OFFICAL_MEMBER:VIEW",
        "token": token
    }
    
    all_items = []
    page_num = 1
    # 设置更大的pageSize以减少请求次数，比如100
    page_size = 100
    total_pages = 1  # 初始值，会在第一次请求后更新
    
    while page_num <= total_pages:
        try:
            payload = {
                "pageNum": page_num,
                "pageSize": page_size,
                "nodeCode": "ALL"
            }
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code == 200:
                json_data = response.json()
                if json_data.get('resultCode') == 200:
                    data = json_data.get('data', {})
                    items = data.get('items', [])
                    all_items.extend(items)
                    
                    # 更新总页数信息
                    total_pages = data.get('totalPage', 1)
                    print(f"已获取第{page_num}页数据，共{total_pages}页，本页{len(items)}条记录")
                    
                    page_num += 1
                else:
                    print(f"API返回错误: {json_data}")
                    break
            else:
                print(f"请求失败，状态码: {response.status_code}")
                # 如果是401错误，可能是token过期，尝试刷新token
                if response.status_code == 401:
                    print("尝试刷新token...")
                    os.remove(TOKEN_INFO_FILE)  # 删除旧token信息
                    token = get_token()  # 获取新token
                    headers["token"] = token
                    continue  # 重试当前页
                break
        except Exception as e:
            print(f"请求过程中发生错误: {e}")
            break
    
    print(f"总共获取了{len(all_items)}条记录")
    return all_items

def process_api_data(conn, items):
    """处理API返回的数据并存入数据库"""
    uid_data = {}
    
    for item in items:
        uid = item.get('userId')
        teacher_name = item.get('learnPathMgr')
        
        # 只有当UID有效且该UID尚未记录时才添加
        if uid is not None and uid not in uid_data:
            uid_data[uid] = teacher_name
    
    if uid_data:  # 确保有数据才执行插入
        cursor = conn.cursor()
        cursor.executemany(
            "INSERT INTO LP_UID_Mapping (uid, teacher_name) VALUES (?, ?)",
            [(uid, name) for uid, name in uid_data.items()]
        )
        conn.commit()
        print(f"成功将{len(uid_data)}条记录插入数据库")

def get_sharable_count(conn, uid):
    """获取用户的可分享次数"""
    cursor = conn.cursor()
    cursor.execute("SELECT count FROM sharable_count WHERE uid = ?", (uid,))
    result = cursor.fetchone()
    return result[0] if result else None

def set_sharable_count(conn, uid, count, created_by):
    """设置用户的可分享次数"""
    cursor = conn.cursor()
    try:
        cursor.execute(
            "REPLACE INTO sharable_count (uid, count, created_by) VALUES (?, ?, ?)",
            (uid, count, created_by)
        )
        conn.commit()
        return True
    except sqlite3.Error as e:
        print(f"设置分享次数时发生错误: {e}")
        return False  # 数据库错误

def main():
    print(f"开始执行同步任务: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    db_path = "/Users/jojo/程序/上传记录数据清洗/user_data.db"
    
    try:
        # 连接到SQLite数据库
        with sqlite3.connect(db_path) as conn:
            reset_table(conn)
            
            # 从API获取数据
            print("从API获取UID和LP对应关系...")
            api_items = fetch_uid_lp_data()
            
            if api_items:
                process_api_data(conn, api_items)
                print("从API获取的数据处理完成并已上传到数据库。")
            else:
                print("API未返回数据，将尝试从CSV文件获取...")
                # 备选方案：如果API获取失败，尝试使用CSV文件
                csv_file_path = "./uid_lp_mapping/csv/会员用户管理表「每日维护」 (29).csv"
                process_csv(conn, csv_file_path)
                print("CSV数据处理完成并已上传到数据库。")
                
    except sqlite3.Error as e:
        print(f"数据库错误: {e}")
    except Exception as e:
        print(f"程序错误: {e}")
    
    print(f"任务完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()