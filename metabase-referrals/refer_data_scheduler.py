import schedule
import time
from datetime import datetime
import pytz
import os
import subprocess
import qiniu
import requests
import json
import logging
import sqlite3
import pandas as pd
import csv
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# 注释掉七牛云配置
'''
access_key = 'R_xGtWIW3yr5SkTFkACujnmgmVbDx2ALb_GaIT8x'
secret_key = '1PSW2lqStHW41nih7e1GNaO8gJBCXTZSWC-GMAV3'
bucket_name = 'mainlandcdn'
domain = 'https://origin.hiko.ink'
'''

# 注释掉钉钉webhook配置
# webhook_url = 'https://oapi.dingtalk.com/robot/send?access_token=78a3921b0385466557ec7dc9eca1a23aa88c889dc9cee21f77263125049024ac'

# 获取当前脚本的目录
current_dir = os.path.dirname(os.path.abspath(__file__))

# 在文件开头添加目标路径定义
COURSE_DB_PATH = '/Users/jojo/程序/表格处理/转介绍表格/jojoin_metabase_courses.sqlite'

def update_database():
    logging.info("开始更新数据库")
    subprocess.run(["python", "metabase_sqlite.py"], check=True)
    logging.info("数据库更新完成")

# 注释掉数据生成函数
'''
def generate_data():
    logging.info("开始生成数据")
    get_refer_script = os.path.join(current_dir, "get_refer_data.py")
    result = subprocess.run(["python", get_refer_script], capture_output=True, text=True, check=True)
    logging.info(result.stdout)
    
    # 解析输出以获取图片路径
    for line in result.stdout.strip().split('\n'):
        if line.startswith("图片文件路径:"):
            image_path = line.split(": ", 1)[1].strip()
            logging.info(f"解析到的图片路径: {image_path}")
            return image_path
    
    raise ValueError("无法从输出中找到图片路径")
'''

# 注释掉七牛云上传函数
'''
def upload_to_qiniu(local_file):
    q = qiniu.Auth(access_key, secret_key)
    key = f"转介绍数据/数据机器人播报/{os.path.basename(local_file)}"
    token = q.upload_token(bucket_name, key, 3600)
    
    ret, info = qiniu.put_file(token, key, local_file)
    if ret is not None:
        return f"{domain}/{key}-samejpg"
    else:
        logging.error(f"上传失败: {info}")
        return None
'''

# 注释掉钉钉消息发送函数
'''
def send_dingtalk_message(image_url):
    timestamp = datetime.now(pytz.timezone('Asia/Shanghai')).strftime("%Y-%m-%d %H:%M")
    markdown_text = f"""### 转介绍数据播报

##### 生成时间:{timestamp}

![screenshot]({image_url})

###### 转介绍数据自动化脚本生成.
"""
    message = {
        "msgtype": "markdown",
        "markdown": {
            "title": "转介绍数据播报",
            "text": markdown_text
        }
    }
    
    # 调试输出
    logging.info(f"准备发送的 markdown 消息:\n{markdown_text}")
    
    headers = {'Content-Type': 'application/json'}
    
    response = requests.post(webhook_url, data=json.dumps(message), headers=headers)
    if response.status_code == 200:
        logging.info("钉钉消息发送成功")
    else:
        logging.error(f"钉钉消息发送失败，状态码：{response.status_code}，响应：{response.text}")
'''

def clean_uid(uid):
    """清理UID，移除逗号并确保是有效的数字字符串"""
    if not uid:
        return None
    cleaned = str(uid).replace(',', '').strip()
    return cleaned if cleaned.isdigit() else None

def parse_time_str(time_str):
    """解析时间字符串
    
    Args:
        time_str: 格式如 "2024/9/9, 11:14" 或 "2024/11/7, 16:08" 的时间字符串
        
    Returns:
        tuple: (年, 月, 日, 时, 分)
    """
    try:
        if pd.isna(time_str) or not time_str:
            return None
            
        # 分割日期和时间
        date_part, time_part = time_str.split(', ')
        year, month, day = date_part.split('/')
        hour, minute = time_part.split(':')
        
        # 转换为整数
        return (
            int(year),
            int(month),  # 处理单位数
            int(day),    # 处理单位数
            int(hour),
            int(minute)
        )
    except Exception as e:
        logging.error(f"时间解析错误 - 输入: {time_str}, 错误: {str(e)}")
        return None

def clean_uid_for_query(uid: str) -> str:
    """清理UID用于查询
    
    Args:
        uid: 原始UID
        
    Returns:
        str: 处理后的UID，包含逗号格式
    """
    try:
        # 移除所有非数字字符
        cleaned = ''.join(c for c in str(uid) if c.isdigit())
        # 转换为带逗号格式 (如 "6890" -> "6,890")
        if len(cleaned) > 3:
            return f"{cleaned[:-3]},{cleaned[-3:]}"
        return cleaned
    except Exception as e:
        logging.error(f"UID清理错误 - 输入: {uid}, 错误: {str(e)}")
        return str(uid)

def clean_uid_for_storage(uid: str) -> str:
    """清理UID用于存储
    
    Args:
        uid: 原始UID (可能包含逗号)
        
    Returns:
        str: 只包含数字的UID
    """
    try:
        return ''.join(c for c in str(uid) if c.isdigit())
    except Exception as e:
        logging.error(f"存储UID清理错误 - 输入: {uid}, 错误: {str(e)}")
        return str(uid)

def update_ambassador_records():
    """更新大使记录表"""
    logging.info("开始更新大使记录")
    try:
        # 连接数据库
        meta_conn = sqlite3.connect('jojoin_metabase.sqlite')
        user_conn = sqlite3.connect('/Users/jojo/程序/上传记录数据清洗/user_data.db')
        
        # 获取特定UID的记录用于调试
        debug_uid = '6890'
        debug_uid_query = clean_uid_for_query(debug_uid)
        logging.info(f"\n=== 调试UID ===")
        logging.info(f"原始UID: {debug_uid}")
        logging.info(f"查询用UID: {debug_uid_query}")
        
        # 验证数据库中的UID格式
        verify_query = """
        SELECT DISTINCT 推荐人UID
        FROM metabase_data
        WHERE 推荐人UID LIKE ?
        """
        cursor = meta_conn.cursor()
        cursor.execute(verify_query, (f"%{debug_uid_query}%",))
        found_uids = cursor.fetchall()
        logging.info(f"数据库中匹配的UID: {found_uids}")
        
        debug_query = """
        SELECT 进量留资时间
        FROM metabase_data
        WHERE 推荐人UID LIKE ?
        AND 进量留资时间 IS NOT NULL
        """
        
        debug_records = pd.read_sql_query(debug_query, meta_conn, params=(f"%{debug_uid_query}%",))
        logging.info(f"\n调试记录:")
        logging.info(f"查询SQL: {debug_query}")
        logging.info(f"查询参数: %{debug_uid_query}%")
        logging.info(f"原始记录数: {len(debug_records)}")
        logging.info("原始时间记录:")
        for idx, row in debug_records.iterrows():
            time_str = row['进量留资时间']
            parsed_time = parse_time_str(time_str)
            logging.info(f"记录 {idx+1}: {time_str} -> {parsed_time}")
            
        # 按正确的时间顺序排序
        sorted_records = debug_records.copy()
        sorted_records['parsed_time'] = sorted_records['进量留资时间'].apply(parse_time_str)
        sorted_records = sorted_records.sort_values(
            by='parsed_time',
            key=lambda x: pd.to_datetime([
                f"{t[0]:04d}-{t[1]:02d}-{t[2]:02d} {t[3]:02d}:{t[4]:02d}:00"
                if t else '1900-01-01 00:00:00'
                for t in x
            ])
        )
        
        logging.info("\n排序后的记录:")
        for idx, row in sorted_records.iterrows():
            logging.info(f"记录 {idx+1}: {row['进量留资时间']}")
            
        if len(sorted_records) >= 2:
            become_time = sorted_records.iloc[1]['进量留资时间']
            logging.info(f"\n确定的成为大使时间: {become_time}")
            
        # 更新查询以使用正确的时间排序
        query = """
        SELECT 
            推荐人UID as uid,
            进量留资时间,
            COUNT(*) as total_referrals
        FROM metabase_data
        WHERE 推荐人UID IS NOT NULL 
        AND TRIM(推荐人UID) != ''
        AND 进量留资时间 IS NOT NULL
        GROUP BY 推荐人UID
        """
        
        df = pd.read_sql_query(query, meta_conn)
        logging.info(f"\n总体统计:")
        logging.info(f"获取到 {len(df)} 条推荐人记录")
        
        # 处理每个推荐人
        for uid in df['uid'].unique():
            query_uid = clean_uid_for_query(uid)  # 用于查询的UID (带逗号)
            storage_uid = clean_uid_for_storage(uid)  # 用于存储的UID (纯数字)
            
            detail_query = """
            SELECT 进量留资时间
            FROM metabase_data
            WHERE 推荐人UID LIKE ? 
            AND 进量留资时间 IS NOT NULL
            """
            
            records = pd.read_sql_query(detail_query, meta_conn, params=(f"%{query_uid}%",))
            
            if len(records) >= 2:
                records['parsed_time'] = records['进量留资时间'].apply(parse_time_str)
                records = records.sort_values(
                    by='parsed_time',
                    key=lambda x: pd.to_datetime([
                        f"{t[0]:04d}-{t[1]:02d}-{t[2]:02d} {t[3]:02d}:{t[4]:02d}:00"
                        if t else '1900-01-01 00:00:00'
                        for t in x
                    ])
                )
                
                become_time = records.iloc[1]['进量留资时间']
                total_referrals = len(records)
                
                cursor = user_conn.cursor()
                # 使用清理后的UID进行存储
                cursor.execute("""
                    INSERT OR REPLACE INTO ambassador_records 
                        (uid, become_time, total_referrals, status, updated_at)
                    VALUES (?, ?, ?, 1, CURRENT_TIMESTAMP)
                """, (storage_uid, become_time, total_referrals))
                
                if uid == debug_uid:
                    logging.info(f"\n更新大使记录:")
                    logging.info(f"查询UID: {query_uid}")
                    logging.info(f"存储UID: {storage_uid}")
                    logging.info(f"成为时间: {become_time}")
                    logging.info(f"总推荐数: {total_referrals}")
        
        user_conn.commit()
        
        cursor = user_conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM ambassador_records")
        total_records = cursor.fetchone()[0]
        
        logging.info(f"\n更新完成:")
        logging.info(f"总记录数: {total_records}")
        logging.info(f"处理的UID数: {len(df['uid'].unique())}")
        
    except Exception as e:
        logging.error(f"更新大使记录失败: {str(e)}")
        raise
    finally:
        if 'cursor' in locals():
            cursor.close()
        meta_conn.close()
        user_conn.close()

def download_course_csv():
    """从metabase下载课程数据CSV"""
    try:
        logging.info("开始下载课程CSV文件...")
        base_url = "https://metabase.jojo.kids"
        login_url = f"{base_url}/api/session"
        api_url = f"{base_url}/api/card/10/query/csv"

        login_data = {
            "username": "chenjiaxiang",
            "password": "Es7Wya2p1Y",
            "remember": True
        }

        session = requests.Session()
        session.headers.update({
            "accept": "application/json",
            "accept-language": "zh-CN,zh;q=0.9",
            "content-type": "application/json",
            "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })

        response = session.post(login_url, json=login_data, verify=False)
        if response.status_code != 200:
            raise Exception("登录失败")

        session_data = response.json()
        session.headers.update({"X-Metabase-Session": session_data['id']})

        params = {"format_rows": "true"}
        data = {"parameters": []}

        response = session.post(api_url, params=params, json=data, verify=False)
        if response.status_code != 200:
            raise Exception("下载CSV失败")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        csv_filename = os.path.join(current_dir, f"temp_course_data_{timestamp}.csv")

        with open(csv_filename, 'wb') as file:
            file.write(response.content)

        logging.info(f"课程CSV文件已下载: {csv_filename}")
        return csv_filename
    except Exception as e:
        logging.error(f"下载课程CSV文件失败: {str(e)}")
        raise

def update_course_database(csv_file):
    """更新课程数据库"""
    try:
        logging.info("开始更新课程数据库")
        
        # 确保目标目录存在
        os.makedirs(os.path.dirname(COURSE_DB_PATH), exist_ok=True)
        
        conn = sqlite3.connect(COURSE_DB_PATH)
        cursor = conn.cursor()

        cursor.execute("DROP TABLE IF EXISTS courses")

        with open(csv_file, 'r', encoding='utf-8') as file:
            csv_reader = csv.reader(file)
            headers = next(csv_reader)

            headers_sql = [f'"{header}" TEXT' for header in headers]
            create_table_sql = f'''CREATE TABLE courses ({', '.join(headers_sql)})'''
            cursor.execute(create_table_sql)

            insert_sql = f'''INSERT INTO courses VALUES ({','.join(['?' for _ in headers])})'''
            cursor.executemany(insert_sql, csv_reader)

        conn.commit()
        logging.info(f"课程数据库已更新到: {COURSE_DB_PATH}")
    except Exception as e:
        logging.error(f"更新课程数据库失败: {str(e)}")
        raise
    finally:
        if conn:
            conn.close()

def update_referrals_database():
    """更新推荐数据库"""
    logging.info("开始更新推荐数据库")
    try:
        subprocess.run(["python", "metabase_referrals.py"], check=True)
        logging.info("推荐数据库更新完成")
    except Exception as e:
        logging.error(f"更新推荐数据库失败: {str(e)}")
        raise

def update_incremental_data():
    """执行增量更新"""
    logging.info("开始执行增量更新")
    try:
        subprocess.run(["python", "scripts/incremental_update.py"], check=True)
        logging.info("增量更新完成")
    except Exception as e:
        logging.error(f"执行增量更新失败: {str(e)}")
        raise

def job():
    try:
        os.chdir(current_dir)
        
        # 更新基础数据库
        update_database()
        logging.info("基础数据库已更新")
        
        # 更新推荐数据库
        update_referrals_database()
        logging.info("推荐数据库已更新")
        
        # 更新大使记录
        update_ambassador_records()
        logging.info("大使记录已更新")
        
        # 更新赠课记录
        update_gift_records()
        logging.info("赠课记录已更新")
        
        # 执行增量更新
        update_incremental_data()
        logging.info("数据增量更新已完成")
        
        # 更新课程数据到指定路径
        csv_file = download_course_csv()
        update_course_database(csv_file)
        
        # 清理临时文件
        if os.path.exists(csv_file):
            os.remove(csv_file)
            logging.info(f"临时课程CSV文件已删除")
            
        logging.info("所有数据更新任务完成")
        
    except Exception as e:
        logging.error(f"任务执行出错: {str(e)}")

def update_gift_records():
    """更新赠课记录"""
    try:
        # 不限制日期，获取所有未处理的记录
        gift_records = get_gift_records()
        
        if not gift_records:
            logging.info("[赠课记录] 没有新的赠课记录需要导入")
            return
            
        # 连接数据库
        conn = sqlite3.connect(USER_DB_PATH)
        cursor = conn.cursor()
        
        # 批量插入数据，使用 INSERT OR IGNORE 避免重复
        insert_sql = """
        INSERT OR IGNORE INTO gift_records (
            referrer_uid, student_uid, teacher_name, refer_time, 
            record_time, is_m0, is_ambassador, ambassador_time,
            gift_amount, gift_type, gift_reason
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        # 准备批量插入的数据
        values = [(
            record['referrer_uid'],
            record['student_uid'],
            record['teacher_name'],
            record['refer_time'],
            record['record_time'],
            record['is_m0'],
            record['is_ambassador'],
            record['ambassador_time'],
            record['gift_amount'],
            record['gift_type'],
            record['gift_reason']
        ) for record in gift_records if record['referrer_uid'] and record['student_uid']]
        
        # 执行批量插入
        cursor.executemany(insert_sql, values)
        conn.commit()
        
        logging.info(f"[赠课记录] 成功导入 {len(values)} 条赠课记录")
        
    except Exception as e:
        logging.error(f"[赠课记录] 更新失败: {str(e)}")
        if 'conn' in locals():
            conn.rollback()
    finally:
        if 'conn' in locals():
            conn.close()

def schedule_jobs():
    beijing_tz = pytz.timezone('Asia/Shanghai')
    
    # 设置每天7点执行一次
    schedule.every().day.at("07:00").do(job).tag('daily')
    
    # 设置每3小时执行一次，直到18:00
    for hour in range(10, 19, 3):
        schedule.every().day.at(f"{hour:02d}:00").do(job).tag('periodic')
    
    logging.info("定时任务已设置")
    
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次

if __name__ == "__main__":
    # 切换到脚本所在目录
    os.chdir(current_dir)
    
    # 立即执行一次作为测试
    job()
    
    # 开始调度任务
    schedule_jobs()
