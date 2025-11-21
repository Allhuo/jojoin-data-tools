#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import requests
import time
import json
import sqlite3

def get_lead_ids_by_uid(uid):
    """通过UID获取线索ID列表"""
    url = "https://admin.jojo.kids/admin-api/cashback/api/ae/customerCapital/getListByPage"
    
    headers = {
        "accept": "application/json",
        "accept-language": "zh-CN,zh;q=0.9,en;q=0.8",
        "applicationkey": "marketing",
        "content-type": "application/json;charset=UTF-8",
        "priority": "u=1, i",
        "resourcekey": "RETENTION_FORM:SEARCH",
        "sec-ch-ua": "\"Not;A=Brand\";v=\"99\", \"Google Chrome\";v=\"139\", \"Chromium\";v=\"139\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"macOS\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "token": "TK-1565387b067d4ae4b79bc78f2a453bf5"
    }
    
    payload = {
        "pageNum": 1,
        "pageSize": 20,
        "userId": str(uid)
    }
    
    try:
        response = requests.post(url, headers=headers, data=json.dumps(payload))
        response.raise_for_status()
        
        data = response.json()
        if data.get('resultCode') == 200:
            items = data.get('data', {}).get('items', [])
            if items:
                sorted_items = sorted(items, key=lambda x: x.get('capitalTime', 0) or 0, reverse=True)
                lead_ids = [item.get('id') for item in sorted_items if item.get('id')]
                return lead_ids
            else:
                return []
        else:
            return []
    except:
        return []

def fetch_user_detail_by_lead_id(lead_id):
    """通过线索ID获取用户详细信息"""
    url = f"https://admin.jojo.kids/admin-api/cashback/api/ae/customerCapital/detail?id={lead_id}"
    
    headers = {
        "accept": "application/json",
        "accept-language": "zh-CN,zh;q=0.9,en;q=0.8",
        "applicationkey": "marketing",
        "priority": "u=1, i",
        "resourcekey": "RETENTION_FORM:WATCH_TEL",
        "sec-ch-ua": "\"Not;A=Brand\";v=\"99\", \"Google Chrome\";v=\"139\", \"Chromium\";v=\"139\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"macOS\"",
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "token": "TK-1565387b067d4ae4b79bc78f2a453bf5"
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        if data.get('resultCode') == 200:
            user_data = data.get('data', {})
            phone = user_data.get('phone', '') or ''
            email = user_data.get('email', '') or ''
            return phone, email
        else:
            return '', ''
    except:
        return '', ''

def fetch_user_contact_info(uid):
    """获取用户联系信息"""
    lead_ids = get_lead_ids_by_uid(uid)
    if not lead_ids:
        return '', ''
    
    best_phone = ''
    best_email = ''
    
    for lead_id in lead_ids:
        phone, email = fetch_user_detail_by_lead_id(lead_id)
        
        if phone and not best_phone:
            best_phone = phone
        if email and not best_email:
            best_email = email
        
        if best_phone and best_email:
            break
        
        time.sleep(0.2)
    
    return best_phone, best_email

def get_user_basic_info(uid):
    """从数据库获取用户基本信息"""
    db_path = '/Users/jojo/程序/表格处理/jojoin_metabase.sqlite'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 转换UID格式
        if uid >= 1000:
            db_uid = f"{uid//1000},{uid%1000:03d}"
        else:
            db_uid = str(uid)
        
        query = 'SELECT * FROM metabase_data_new WHERE "用户ID" = ?'
        cursor.execute(query, (db_uid,))
        result = cursor.fetchone()
        
        if result:
            # 获取列名
            column_names = [description[0] for description in cursor.description]
            user_data = dict(zip(column_names, result))
            
            # 提取需要的信息
            baby_name = user_data.get('用户宝宝昵称', '')
            registration_time = user_data.get('注册时间', '')
            payment_time = user_data.get('支付时间', '')
            advisor = user_data.get('分配的顾问', '')
            
            # 从首次渠道参数判断渠道类型
            channel_param = user_data.get('首次渠道参数', '')
            if 'WANDOUTMK' in channel_param:
                channel = '豌豆TMK'
            else:
                channel = '豌豆扩科'
            
            conn.close()
            return {
                'baby_name': baby_name,
                'registration_time': registration_time,
                'payment_time': payment_time,
                'advisor': advisor,
                'channel': channel
            }
        else:
            conn.close()
            return None
    except Exception as e:
        return None

def main():
    # 豌豆渠道已退费用户UID列表
    wandou_refunded_uids = [6784, 9529, 7519, 12594, 8691, 3360, 11322, 5764, 9795, 4858, 8483, 12263, 3968, 11684, 7138, 5491, 7366, 8465]
    
    print(f"开始处理 {len(wandou_refunded_uids)} 个豌豆渠道已退费用户...")
    
    refunded_users_data = []
    
    for i, uid in enumerate(wandou_refunded_uids):
        print(f"\n处理进度: {i+1}/{len(wandou_refunded_uids)} - UID: {uid}")
        
        # 获取基本信息
        basic_info = get_user_basic_info(uid)
        if not basic_info:
            print(f"UID {uid}: 未找到基本信息，跳过")
            continue
        
        # 获取联系信息
        phone, email = fetch_user_contact_info(uid)
        print(f"UID {uid}: phone={phone}, email={email}")
        
        # 构造用户数据
        user_data = {
            'UID': uid,
            '宝贝昵称': basic_info['baby_name'],
            '性别': '',  # 数据库中无此字段
            '成交级别': '',  # 需要从其他来源获取
            '宝贝年龄': '',  # 需要从其他来源获取
            '学管': '',  # 需要从其他来源获取
            '顾问': basic_info['advisor'],
            '成交时间（新签）': basic_info['payment_time'] or basic_info['registration_time'],
            '渠道': basic_info['channel'],
            '上课老师': '',  # 需要从其他来源获取
            '手机号': phone,
            '邮箱': email,
            '用户状态': '已退费'
        }
        
        refunded_users_data.append(user_data)
        
        # 每处理3个用户休息一下
        if (i + 1) % 3 == 0:
            print(f"已处理 {i+1} 个用户，休息1秒...")
            time.sleep(1)
    
    print(f"\n成功处理 {len(refunded_users_data)} 个已退费用户")
    
    # 保存数据
    if refunded_users_data:
        # 读取现有Excel文件
        existing_df = pd.read_excel('豌豆渠道成交用户数据.xlsx', sheet_name='豌豆渠道成交用户')
        
        # 为现有数据添加用户状态列
        if '用户状态' not in existing_df.columns:
            existing_df['用户状态'] = '正常'
        
        # 创建已退费用户数据框
        refunded_df = pd.DataFrame(refunded_users_data)
        
        # 合并数据
        combined_df = pd.concat([existing_df, refunded_df], ignore_index=True)
        
        # 保存到新文件
        output_filename = '豌豆渠道完整用户数据.xlsx'
        with pd.ExcelWriter(output_filename, engine='openpyxl') as writer:
            combined_df.to_excel(writer, sheet_name='豌豆渠道用户数据', index=False)
            
            # 自动调整列宽
            worksheet = writer.sheets['豌豆渠道用户数据']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"\n数据已保存到: {output_filename}")
        print(f"总用户数: {len(combined_df)}")
        print(f"正常用户: {len(combined_df[combined_df['用户状态'] == '正常'])}")
        print(f"已退费用户: {len(combined_df[combined_df['用户状态'] == '已退费'])}")

if __name__ == "__main__":
    main()
