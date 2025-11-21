#!/usr/bin/env python3
import pymysql
import argparse
import sys

def test_connection(host, port, user, password, database):
    """测试数据库连接"""
    print(f"尝试连接到MySQL数据库...")
    print(f"主机: {host}")
    print(f"端口: {port}")
    print(f"用户: {user}")
    print(f"数据库: {database}")
    
    try:
        connection = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            connect_timeout=10
        )
        
        print("连接成功!")
        
        # 测试查询
        with connection.cursor() as cursor:
            print(f"\n执行测试查询...")
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"数据库表:")
            for table in tables:
                print(f"  - {table[0]}")
        
        connection.close()
        return True
        
    except Exception as e:
        print(f"连接失败: {str(e)}")
        return False

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="测试MySQL数据库连接")
    parser.add_argument("--host", default="172.30.134.21", help="数据库主机地址")
    parser.add_argument("--port", type=int, default=3306, help="数据库端口")
    parser.add_argument("--user", default="root", help="数据库用户名")
    parser.add_argument("--password", default="ePrNYw8sLP5XEpnj", help="数据库密码")
    parser.add_argument("--db", default="jojoin_database_new", help="测试数据库名")
    
    args = parser.parse_args()
    
    success = test_connection(
        host=args.host,
        port=args.port,
        user=args.user,
        password=args.password,
        database=args.db
    )
    
    if not success:
        sys.exit(1) 