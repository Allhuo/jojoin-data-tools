import requests
import logging
import sqlite3
from datetime import datetime
import time
# 配置日志
logging.basicConfig(
    filename='retry_failed_tasks.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def get_token():
    """获取API认证token"""
    try:
        response = requests.post(
            "http://10.131.96.190:9011/api/login",
            json={"password": "HcLwNdfzae9VtVQLioHvAeDL",
                  "isAdminLogin": True},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            return response.json()['token']
        else:
            logging.error(f"Token获取失败: {response.text}")
            return None
            
    except Exception as e:
        logging.error(f"Token获取异常: {str(e)}")
        return None

def process_gift_course(post_id, uid, token):
    """处理单个赠课任务"""
    conn = sqlite3.connect('user_data.db')
    cursor = conn.cursor()
    try:
        # 判断课时数
        cursor.execute("""
            SELECT COUNT(*) FROM user_posts 
            WHERE UID = ? AND gift_status = '已赠送'
        """, (uid,))
        course_hours = 2 if cursor.fetchone()[0] == 0 else 1
        
        # 生成备注信息
        cursor.execute("SELECT 分享日期 FROM user_posts WHERE id = ?", (post_id,))
        share_date = datetime.strptime(cursor.fetchone()[0], '%Y-%m-%d').date()
        week_number = share_date.isocalendar()[1]
        remark = f"{uid}参与{share_date.year}年第{week_number}自然周周打卡活动获得赠课"
        
        # 准备请求数据
        data = {
            "userId": uid,
            "courseHours": course_hours,
            "channelType": "打卡",
            "remark": remark
        }
        
        # 调用赠课API
        response = requests.post(
            "http://10.131.96.190:9011/api/gift-course",
            json=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}"
            }
        )
        
        result = response.json()
        
        if result.get('success'):
            cursor.execute("""
                UPDATE user_posts 
                SET gift_status = '已赠送',
                    actual_gift_time = ?,
                    gift_result = ?
                WHERE id = ?
            """, (datetime.now(), str(result), post_id))
            logging.info(f"赠课成功 - 任务ID: {post_id}, 用户ID: {uid}")
        else:
            cursor.execute("""
                UPDATE user_posts 
                SET gift_status = '赠送失败',
                    actual_gift_time = ?,
                    gift_result = ?,
                    gift_error = ?
                WHERE id = ?
            """, (datetime.now(), str(result), result.get('message'), post_id))
            logging.error(f"赠课失败 - 任务ID: {post_id}, 用户ID: {uid}, 错误: {result.get('message')}")
        
        conn.commit()
        
    except Exception as e:
        logging.error(f"处理任务 {post_id} 失败: {str(e)}")
        cursor.execute("""
            UPDATE user_posts 
            SET gift_status = '赠送失败',
                gift_error = ?
            WHERE id = ?
        """, (str(e), post_id))
        conn.commit()
    finally:
        conn.close()

def main():
    logging.info("开始处理失败任务...")
    
    # 获取token
    token = get_token()
    if not token:
        logging.error("获取token失败,退出程序")
        return
        
    conn = sqlite3.connect('user_data.db')
    cursor = conn.cursor()
    
    try:
        # 获取所有失败任务
        cursor.execute("""
            SELECT id, UID 
            FROM user_posts 
            WHERE gift_status = '赠送失败'
            ORDER BY id ASC
        """)
        failed_tasks = cursor.fetchall()
        
        if not failed_tasks:
            logging.info("没有需要处理的失败任务")
            return
            
        logging.info(f"找到 {len(failed_tasks)} 个失败任务")
        
        # 处理每个失败任务
        for task in failed_tasks:
            post_id, uid = task
            logging.info(f"正在处理任务 {post_id}")
            process_gift_course(post_id, uid, token)
            time.sleep(1)
            
        logging.info("所有失败任务处理完成")
        
    except Exception as e:
        logging.error(f"处理失败任务时出错: {str(e)}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()