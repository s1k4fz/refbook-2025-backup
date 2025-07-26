#!/bin/bash

# 生产环境重启脚本 - 用于应用超时配置修改
# 使用方法: ./restart_production.sh

echo "🔄 正在重启 Refbook Backend 服务..."
echo "=================================="

# 检查当前是否有 gunicorn 进程在运行
if pgrep -f "gunicorn" > /dev/null; then
    echo "📋 发现运行中的 Gunicorn 进程"
    ps aux | grep gunicorn | grep -v grep
    echo ""
    
    echo "🛑 停止现有服务..."
    pkill -f gunicorn
    
    # 等待进程完全停止
    sleep 5
    
    # 检查是否还有残留进程
    if pgrep -f "gunicorn" > /dev/null; then
        echo "⚠️  强制停止残留进程..."
        pkill -9 -f gunicorn
        sleep 2
    fi
    
    echo "✅ 服务已停止"
else
    echo "ℹ️  未发现运行中的 Gunicorn 进程"
fi

echo ""
echo "🚀 启动服务..."

# 检查启动脚本是否存在
if [ -f "./start_production.sh" ]; then
    # 确保脚本有执行权限
    chmod +x ./start_production.sh
    
    # 启动服务
    ./start_production.sh
    
    echo ""
    echo "⏱️  等待服务启动..."
    sleep 10
    
    # 检查服务是否成功启动
    if pgrep -f "gunicorn" > /dev/null; then
        echo "✅ 服务启动成功！"
        echo ""
        echo "📊 当前进程状态:"
        ps aux | grep gunicorn | grep -v grep
        echo ""
        echo "🌐 服务访问地址: http://api.s4kura.cc:8080"
        echo "⏰ 新的超时配置: 12分钟 (720秒)"
        echo ""
        echo "📝 测试建议:"
        echo "   可以发送一个复杂问题测试新的超时配置"
        echo "   监控日志: tail -f /var/log/refbook-backend.log"
    else
        echo "❌ 服务启动失败！"
        echo "请检查错误日志并手动启动服务"
        exit 1
    fi
else
    echo "❌ 未找到 start_production.sh 脚本"
    echo "请确保在项目根目录执行此脚本"
    exit 1
fi

echo ""
echo "🎉 重启完成！"
