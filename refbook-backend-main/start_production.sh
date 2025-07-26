#!/bin/bash

# 生产环境启动脚本
# 文件: start_production.sh

echo "🚀 启动 RefBook Backend 生产环境服务器"

# 设置Django设置模块
export DJANGO_SETTINGS_MODULE=server.settings

# 检查OpenAI API密钥
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  警告: 未检测到 OPENAI_API_KEY 环境变量"
    echo "   请确保已设置 OpenAI API 密钥"
fi

# 收集静态文件
echo "📦 收集静态文件..."
python manage.py collectstatic --noinput

# 应用数据库迁移
echo "🔄 执行数据库迁移..."
python manage.py migrate

# 创建超级用户（如果需要）
echo "👤 检查超级用户..."
python manage.py shell -c "
from django.contrib.auth import get_user_model;
User = get_user_model();
if not User.objects.filter(is_superuser=True).exists():
    print('创建默认超级用户...');
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123');
    print('✅ 默认超级用户已创建 - 用户名: admin, 密码: admin123');
else:
    print('✅ 超级用户已存在');
"

# 启动Gunicorn服务器
echo "🌐 启动Gunicorn服务器在端口 8080..."
echo "   服务器地址: http://api.s4kura.cc:8080"
echo "   管理后台: http://api.s4kura.cc:8080/admin/"

gunicorn --config gunicorn.conf.py server.wsgi:application
