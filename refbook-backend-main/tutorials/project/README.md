# 📚 Refbook Backend - 智能教育AI后端系统

> 基于Django + OpenAI Agents SDK的现代化教育AI后端，提供智能问答和个性化教材生成服务

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Django](https://img.shields.io/badge/Django-5.2.4-green.svg)](https://djangoproject.com)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-orange.svg)](https://openai.com)

## ✨ 核心功能

### 🎓 智能问答系统 (Teacher API)
- 多轮对话式教学问答
- 三重AI智能体协作（Solution + Suggestion + Assistant）
- 结构化教学内容生成
- 实时进度日志

### 📖 个性化教材生成 (Refbook API)  
- 5步式智能教材生成流程
- 从需求分析到内容填充的完整工作流
- 结构化JSON格式输出
- 批量处理性能优化

## 🚀 快速开始

### 环境要求
- Python 3.11+
- OpenAI API密钥

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd refbook-backend
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS/Linux
   # venv\Scripts\activate   # Windows
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **配置API密钥**
   ```bash
   echo "your-openai-api-key" > api_key.txt
   ```

5. **初始化数据库**
   ```bash
   python manage.py migrate
   ```

6. **启动服务**
   ```bash
   python manage.py runserver
   ```

7. **验证API**
   ```bash
   python api_guide_validator.py
   ```

## 📡 API端点

### Teacher API - 智能问答
```bash
POST /get_answer/
Content-Type: application/json

{
  "start_message": "什么是Python的字典？请详细解释其用法和特点。"
}
```

### Refbook API - 教材生成
```bash
POST /get_book/
Content-Type: application/json

{
  "start_message": "我想学习Python基础语法，包括变量、数据类型、控制结构等内容"
}
```

## 📋 项目结构

```
refbook-backend/
├── 🌐 Django服务层
│   ├── server/          # 项目配置
│   ├── teacher/         # Teacher API应用
│   └── refbook/         # Refbook API应用
├── 🤖 AI智能体层
│   └── agent/
│       ├── teacher/     # 教师智能体系统
│       └── refbook/     # 教材生成智能体
├── 🧪 测试工具
└── 📚 文档
```

## 📖 文档

- [📋 API调用指南](API_GUIDE.md) - 完整的API接口文档
- [🏗️ 项目概览](PROJECT_OVERVIEW.md) - 详细的架构和功能说明  
- [✅ 部署检查清单](DEPLOYMENT_CHECKLIST.md) - 生产部署指南

## 🛠️ 开发工具

- `api_guide_validator.py` - API功能验证工具
- `test_real_api.py` - 真实API测试脚本
- `test/` - 单元测试套件

## 🔧 技术特性

- **异步处理**: 全异步工作流，高并发性能
- **批量优化**: OptimizedBatchProcessor提升API效率
- **智能限流**: 自动速率控制避免API限额
- **完善日志**: 详细的进度追踪和错误报告
- **模块化设计**: Django应用与AI智能体清晰分离

## 🤝 开发团队

- **前端开发者**: 查看 [API_GUIDE.md](API_GUIDE.md) 了解接口规范
- **后端开发者**: 参考 `agent/` 目录了解AI工作流实现  
- **运维人员**: 使用 [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md) 进行部署

## 📄 许可证

本项目采用 [许可证名称] 开源许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

---

*Refbook Backend - 让AI助力教育，让学习更加智能* 🎯
