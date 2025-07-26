# 📋 Refbook Backend 项目概览

## 项目简介

Refbook Backend是一个基于Django的教育AI后端系统，集成OpenAI Agents SDK，提供两个核心功能：
1. **智能问答系统** (Teacher API) - 多轮对话式教学问答
2. **个性化教材生成** (Refbook API) - 结构化学习材料自动生成

## 技术栈

- **框架**: Django 5.2.4
- **语言**: Python 3.11+
- **AI模型**: OpenAI GPT-4.1 + GPT-4o-mini
- **数据库**: SQLite3 (开发环境)
- **异步处理**: asyncio + OpenAI Agents SDK

## 项目架构

```
refbook-backend/
├── 🔧 配置文件
│   ├── manage.py              # Django管理脚本
│   ├── requirements.txt       # Python依赖
│   ├── api_key.txt           # OpenAI API密钥
│   └── db.sqlite3            # SQLite数据库
│
├── 🌐 Django服务层
│   ├── server/               # Django项目配置
│   │   ├── settings.py       # 项目设置(含API密钥加载)
│   │   ├── urls.py          # URL路由配置
│   │   └── wsgi.py          # WSGI服务器接口
│   │
│   ├── teacher/             # Teacher API应用
│   │   └── views.py         # 问答API视图(/get_answer/)
│   │
│   └── refbook/             # Refbook API应用
│       └── views.py         # 教材生成API视图(/get_book/)
│
├── 🤖 AI智能体层
│   └── agent/
│       ├── core/            # 核心工具和数据类型
│       │   ├── datatype.py  # 数据结构定义
│       │   └── general.py   # 通用工具函数
│       │
│       ├── teacher/         # 教师智能体系统
│       │   ├── workflow.py  # 教学工作流(多轮对话)
│       │   ├── solution.py  # 解决方案生成
│       │   ├── suggestion.py # 建议优化
│       │   └── assistant.py # 教学助手
│       │
│       └── refbook/         # 教材生成智能体
│           ├── workflow.py  # 教材生成工作流(5步流程)
│           ├── requirement.py # 需求分析
│           ├── outline.py   # 大纲生成
│           ├── resource.py  # 资源收集
│           ├── filling.py   # 内容填充
│           └── prettier.py  # 格式美化
│
├── 🧪 测试工具
│   ├── test_real_api.py     # 真实API测试
│   ├── api_guide_validator.py # API指南验证工具
│   └── test/                # 单元测试套件
│
└── 📚 文档
    ├── README.md            # 项目说明
    ├── API_GUIDE.md         # 完整API调用指南
    ├── DEPLOYMENT_CHECKLIST.md # 部署检查清单
    └── LICENSE              # 开源协议
```

## 核心功能流程

### 🎓 Teacher API 工作流
```
用户问题 → Django视图 → Teacher Workflow → 多轮AI对话 → 结构化答案
          ↓
    1. 初始解决方案生成
    2. 多角度建议优化  
    3. 助手最终整理
          ↓
     JSON格式教学内容
```

### 📚 Refbook API 工作流
```
学习需求 → Django视图 → Refbook Workflow → 5步生成流程 → 完整教材
          ↓
    1. 需求分析与理解
    2. 教材大纲设计
    3. 学习资源收集
    4. 章节内容填充
    5. 格式美化优化
          ↓
     结构化JSON教材
```

## API端点总结

| 端点 | 方法 | 功能 | 输入 | 输出 |
|------|------|------|------|------|
| `/get_answer/` | POST | 智能问答 | `{"start_message": "问题"}` | 结构化教学答案 |
| `/get_book/` | POST | 生成教材 | `{"start_message": "学习需求"}` | 完整JSON教材 |

## 特色功能

### ✨ 智能特性
- **多Agent协作**: Teacher系统采用Solution + Suggestion + Assistant三重协作
- **批量处理优化**: 内置OptimizedBatchProcessor提升API调用效率
- **速率限制**: 智能速率控制避免API限额
- **异步处理**: 全异步工作流提升并发性能

### 🔍 监控与调试
- **进度日志**: 每个工作流步骤都有详细日志输出
- **错误处理**: 完善的异常捕获和用户友好错误信息
- **性能追踪**: 请求时间和资源使用监控

### 🛡️ 安全与稳定性
- **输入验证**: 严格的参数验证和清理
- **CSRF保护**: API端点正确配置CSRF豁免
- **密钥管理**: 安全的API密钥加载机制

## 快速开始

1. **环境准备**
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **配置API密钥**
   ```bash
   echo "your-openai-api-key" > api_key.txt
   ```

3. **启动服务**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

4. **验证API**
   ```bash
   python api_guide_validator.py
   ```

## 开发团队指南

- **前端开发者**: 参考 `API_GUIDE.md` 了解完整API规范
- **后端开发者**: 查看 `agent/` 目录了解AI工作流实现
- **运维人员**: 使用 `DEPLOYMENT_CHECKLIST.md` 进行部署检查

## 项目优势

1. **模块化设计**: Django应用和AI智能体清晰分离
2. **可扩展架构**: 易于添加新的AI工作流和API端点
3. **生产就绪**: 完整的错误处理、日志和监控
4. **开发友好**: 丰富的测试工具和文档
5. **性能优化**: 批量处理和异步架构提升效率

---

*本项目为教育AI后端系统，致力于通过先进的AI技术提升教学和学习体验。*
