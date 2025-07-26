# Refbook Backend

基于 Django + OpenAI Agents SDK 的 AI 问答和教材生成后端服务。

## 🚀 快速开始

### 环境配置

```bash
# 设置 OpenAI API 密钥
export OPENAI_API_KEY="your-api-key"

# 安装依赖
pip install -r requirements.txt

# 数据库迁移
python manage.py migrate

# 启动开发服务器
python manage.py runserver
```

### 生产环境部署

```bash
# 启动生产服务器
./start_production.sh
```

## 📁 项目结构

```text
refbook-backend/
├── agent/                 # AI Agent 核心模块
│   ├── core/             # 核心功能
│   ├── refbook/          # 教材生成
│   └── teacher/          # AI 教师
├── refbook/              # Django 应用 - 教材管理
├── teacher/              # Django 应用 - 教师功能
├── server/               # Django 项目配置
├── tutorials/            # 项目文档
└── manage.py            # Django 管理脚本
```

## 🌐 API 访问

生产环境: `http://api.s4kura.cc:8080`

## 📚 文档

详细文档请查看 `tutorials/` 目录：

- [API 使用指南](tutorials/api/)
- [部署说明](tutorials/deployment/)
- [项目文档](tutorials/project/)
- [性能优化](tutorials/optimization/)

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件
