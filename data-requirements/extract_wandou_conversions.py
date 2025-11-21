#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import sys

def main():
    # 读取豌豆渠道用户ID
    print("正在读取豌豆渠道用户ID...")
    with open('/Users/jojo/程序/数据需求/wandou_user_ids_clean.txt', 'r') as f:
        wandou_ids = set(f.read().strip().split('\n'))
    print(f"找到 {len(wandou_ids)} 个豌豆渠道用户ID")
    
    # 读取会员用户管理表CSV
    print("正在读取会员用户管理表...")
    csv_file = '/Users/jojo/程序/数据需求/会员用户管理表「每日维护」.csv'
    
    try:
        # 读取CSV文件，跳过第一行（空行），第二行作为表头
        df = pd.read_csv(csv_file, skiprows=[0], header=0, encoding='utf-8')
        print(f"CSV文件总共有 {len(df)} 行数据")
        
        # 查看前几列的名称
        print("CSV文件的列名:")
        for i, col in enumerate(df.columns[:10]):
            print(f"第{i+1}列: {col}")
            
        # 获取UID列（第2列）和成交级别列（第8列）
        uid_col = df.columns[1]  # 第2列
        level_col = df.columns[7]  # 第8列
        
        print(f"UID列名: {uid_col}")
        print(f"成交级别列名: {level_col}")
        
        # 清洗UID列，去除空值并转换为整数再转为字符串
        df = df[df[uid_col].notna()]
        df[uid_col] = df[uid_col].astype(int).astype(str)
        
        # 确保豌豆渠道ID也是字符串格式
        wandou_ids = {str(uid).strip() for uid in wandou_ids if uid.strip()}
        
        # 匹配豌豆渠道用户
        matched_users = df[df[uid_col].isin(wandou_ids)]
        print(f"在成交用户中找到 {len(matched_users)} 个豌豆渠道用户")
        
        if len(matched_users) > 0:
            # 显示成交级别分布
            print("\n豌豆渠道成交用户级别分布:")
            level_counts = matched_users[level_col].value_counts()
            for level, count in level_counts.items():
                print(f"  {level}: {count}人")
            
            # 保存匹配的数据到新的CSV文件
            output_file = '/Users/jojo/程序/数据需求/豌豆渠道成交用户数据.csv'
            matched_users.to_csv(output_file, index=False, encoding='utf-8-sig')
            print(f"\n数据已保存到: {output_file}")
            
            # 显示部分示例数据
            print("\n示例数据 (前5行):")
            print(matched_users[[uid_col, level_col]].head())
            
        else:
            print("未找到匹配的成交用户")
            
    except Exception as e:
        print(f"处理CSV文件时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
