#!/bin/bash

# 检查程序是否在运行
check_status() {
    if pgrep -f "python.*gift_course_handler.py" > /dev/null; then
        echo "程序正在运行中"
        ps aux | grep "python.*gift_course_handler.py" | grep -v grep
    else
        echo "程序未运行"
    fi
}

# 停止程序
stop_program() {
    if pgrep -f "python.*gift_course_handler.py" > /dev/null; then
        echo "正在停止程序..."
        pkill -f "python.*gift_course_handler.py"
        sleep 2
        if pgrep -f "python.*gift_course_handler.py" > /dev/null; then
            echo "程序未能正常停止，尝试强制停止..."
            pkill -9 -f "python.*gift_course_handler.py"
        fi
        echo "程序已停止"
    else
        echo "程序未在运行"
    fi
}

# 启动程序
start_program() {
    if pgrep -f "python.*gift_course_handler.py" > /dev/null; then
        echo "程序已经在运行中"
        return
    fi
    
    echo "正在启动程序..."
    nohup python3 gift_course_handler.py > gift_handler_output.log 2>&1 &
    
    # 等待几秒检查是否成功启动
    sleep 3
    if pgrep -f "python.*gift_course_handler.py" > /dev/null; then
        echo "程序已成功启动"
        echo "可以使用以下命令查看日志："
        echo "tail -f gift_handler.log     # 查看程序日志"
        echo "tail -f gift_handler_output.log  # 查看程序输出"
    else
        echo "程序启动失败，请检查gift_handler_output.log文件查看错误信息"
    fi
}

# 重启程序
restart_program() {
    echo "正在重启程序..."
    stop_program
    sleep 2
    start_program
}

# 根据命令行参数执行相应操作
case "$1" in
    start)
        start_program
        ;;
    stop)
        stop_program
        ;;
    restart)
        restart_program
        ;;
    status)
        check_status
        ;;
    *)
        echo "使用方法: $0 {start|stop|restart|status}"
        echo "  start   - 启动程序"
        echo "  stop    - 停止程序"
        echo "  restart - 重启程序"
        echo "  status  - 查看运行状态"
        exit 1
        ;;
esac

exit 0 