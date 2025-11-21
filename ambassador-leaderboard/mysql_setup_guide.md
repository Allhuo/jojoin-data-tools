# MySQL本地安装和配置指南

## 1. 在macOS上安装MySQL

### 使用Homebrew安装MySQL

```bash
# 安装Homebrew（如果尚未安装）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装MySQL
brew install mysql
```

### 启动MySQL服务

```bash
# 启动MySQL服务
brew services start mysql

# 查看服务状态
brew services list
```

### 初始设置

```bash
# 运行安全配置向导
mysql_secure_installation
```

在向导中：
- 选择密码验证策略（推荐MEDIUM）
- 设置root用户密码
- 移除匿名用户
- 禁止root远程登录
- 删除测试数据库
- 重新加载权限表

## 2. 创建数据库和用户

```bash
# 登录MySQL
mysql -u root -p
```

输入root密码后，执行以下SQL：

```sql
-- 创建数据库
CREATE DATABASE jojoin_database CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- 创建用户并授权
CREATE USER 'hiko'@'%' IDENTIFIED BY 'Hk9P$w2xZ8fU7bG3';
GRANT ALL PRIVILEGES ON jojoin_database.* TO 'hiko'@'%';
GRANT REPLICATION CLIENT ON *.* TO 'hiko'@'%';

-- 创建复制专用用户
CREATE USER 'repl'@'%' IDENTIFIED BY 'Hk9P$w2xZ8fU7bG3';
GRANT REPLICATION SLAVE ON *.* TO 'repl'@'%';

-- 应用更改
FLUSH PRIVILEGES;

-- 退出
EXIT;
```

## 3. 配置MySQL主库

### 编辑MySQL配置文件

```bash
# 找到MySQL配置文件位置
mysql --help | grep my.cnf

# 如果不存在，创建配置文件
sudo mkdir -p /usr/local/etc/my.cnf.d
sudo touch /usr/local/etc/my.cnf
```

编辑配置文件：

```bash
sudo nano /usr/local/etc/my.cnf
```

添加以下内容：

```ini
[mysqld]
# 服务器ID，必须唯一
server-id=1

# 二进制日志配置
log_bin=mysql-bin
binlog_format=ROW

# 只复制指定数据库
binlog_do_db=jojoin_database

# 设置binlog过期时间（天）
expire_logs_days=7

# 允许最大连接数
max_connections=150

# 字符集
character-set-server=utf8mb4
collation-server=utf8mb4_unicode_ci

# 禁用符号链接
symbolic-links=0

# 错误日志
log-error=/usr/local/var/mysql/mysql_error.log

# 慢查询日志
slow_query_log=1
slow_query_log_file=/usr/local/var/mysql/mysql_slow.log
long_query_time=2

[client]
default-character-set=utf8mb4
```
### 重启MySQL服务

```bash
brew services restart mysql
```

### 验证主库配置

```bash
mysql -u root -p -e "SHOW MASTER STATUS\G"
```

记下File和Position值，后续配置从库时需要使用。

## 4. 测试同步脚本

### 安装Python依赖

```bash
pip3 install pymysql
```

### 运行同步脚本

```bash
cd 项目目录
chmod +x sync_scripts/run_sync.sh
./sync_scripts/run_sync.sh
```

### 设置定时任务

```bash
chmod +x sync_scripts/setup_crontab.sh
./sync_scripts/setup_crontab.sh
```

## 5. 远程服务器配置为从库

### 远程服务器上创建同名数据库

在远程服务器上执行：

```sql
CREATE DATABASE jojoin_database CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 配置MySQL从库

编辑远程服务器的MySQL配置文件：

```bash
sudo nano /etc/my.cnf
```

添加或修改以下配置：

```ini
[mysqld]
# 从库服务器ID，必须唯一
server-id=2

# 中继日志配置
relay_log=mysql-relay-bin

# 只复制指定数据库
replicate_do_db=jojoin_database
```

重启远程MySQL服务：

```bash
sudo systemctl restart mysqld
```

### 配置主从复制

在远程MySQL中执行：

```sql
-- 停止当前从库进程（如果有）
STOP SLAVE;

-- 配置主库连接信息
CHANGE MASTER TO
  MASTER_HOST='你的Zerotier IP地址',
  MASTER_USER='repl',
  MASTER_PASSWORD='Hk9P$w2xZ8fU7bG3',
  MASTER_LOG_FILE='之前记录的File值',
  MASTER_LOG_POS=之前记录的Position值;

-- 启动从库进程
START SLAVE;

-- 检查从库状态
SHOW SLAVE STATUS\G
```

确认Slave_IO_Running和Slave_SQL_Running均为Yes。

## 6. 故障排除

### 从库连接问题

- 检查防火墙设置是否允许MySQL通信端口(3306)
- 确认Zerotier网络连接正常
- 验证主库用户权限和密码

### 数据复制问题

如果复制停止，检查从库状态：

```sql
SHOW SLAVE STATUS\G
```

查看Last_Error字段，根据错误信息修复问题。

### 跳过复制错误

如果遇到非关键错误且希望跳过：

```sql
-- 跳过一个事件
SET GLOBAL sql_slave_skip_counter = 1;
START SLAVE;
``` 
