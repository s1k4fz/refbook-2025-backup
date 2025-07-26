# Refbook Backend API 调用指南

## 项目概述

Refbook Backend 是一个基于 Django + OpenAI Agents SDK 构建的智能教育后端服务，提供两个核心功能：
- **Teacher API**: 智能问答系统，基于多Agent辩论机制生成高质量教学内容
- **Refbook API**: 智能参考书生成系统，基于用户需求自动生成结构化学习材料

---

## 服务器信息

### 基础配置
- **框架**: Django 5.2.4
- **Python版本**: 3.11.13
- **数据库**: SQLite3
- **AI引擎**: OpenAI Agents SDK (GPT-4.1 + GPT-4o-mini)

### 本地开发环境
```bash
# 服务器地址
http://127.0.0.1:8000

# 启动命令
cd /path/to/refbook-backend
/path/to/venv/bin/python manage.py runserver
```

---

## API 端点详情

### 1. Teacher API - 智能问答 

#### 基本信息
- **URL**: `/get_answer/`
- **方法**: `POST`
- **功能**: 接收学生问题，通过多Agent辩论机制生成高质量教学回答

#### 请求格式

**Content-Type 1: application/json**
```json
{
    "start_message": "什么是Python的字典？请详细解释其用法和特点。"
}
```

**Content-Type 2: application/x-www-form-urlencoded**
```
start_message=什么是Python的字典？请详细解释其用法和特点。
```

#### 请求参数
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| start_message | string | 是 | 学生提出的问题，支持各类编程、学习相关问题 |

#### 响应格式

**成功响应 (HTTP 200)**
```json
{
    "status": "success",
    "answer": "【最终教学方案：Python字典系统讲解与项目实践】\n\n### 1. 问题概述\n\n本课题旨在帮助学生全面理解并掌握Python中的"字典"数据结构...\n\n### 2. 核心知识讲解\n\n#### 2.1 字典基本概念\n- **定义**：字典是Python中的映射类型...\n\n### 3. 实例演示\n\n...\n\n### 4. 要点总结\n\n..."
}
```

**失败响应 (HTTP 500)**
```json
{
    "status": "failure",
    "error": "assistant" // 或其他错误类型
}
```

**异常响应 (HTTP 500)**
```json
{
    "status": "error",
    "message": "具体错误信息"
}
```

#### 工作流程
1. **初始解决方案生成** - Solution Agent 生成初始回答
2. **多轮辩论优化** - Solution Agent 与 Suggestion Agent 进行2轮辩论
3. **最终答案整合** - Assistant Agent 整合辩论结果生成最终教学方案

#### 执行时间
- **预估时间**: 1-3分钟
- **实际测试**: 约2分钟左右

---

### 2. Refbook API - 智能参考书生成

#### 基本信息
- **URL**: `/get_book/`
- **方法**: `POST`
- **功能**: 根据学习需求自动生成结构化参考书内容

#### 请求格式

**Content-Type 1: application/json**
```json
{
    "start_message": "我想学习Python基础语法，包括变量、数据类型、控制结构等内容"
}
```

**Content-Type 2: application/x-www-form-urlencoded**
```
start_message=我想学习Python基础语法，包括变量、数据类型、控制结构等内容
```

#### 请求参数
| 参数名 | 类型 | 必填 | 描述 |
|--------|------|------|------|
| start_message | string | 是 | 学习需求描述，支持各类技术学习主题 |

#### 响应格式

**成功响应 (HTTP 200)**
```json
{
    "status": "success",
    "value": "{\n    \"title\": \"Python核心数据类型详解与应用\",\n    \"chapters\": [\n        {\n            \"title\": \"数据类型基础\",\n            \"topics\": [\n                {\n                    \"title\": \"Python变量类型概述\",\n                    \"knowledges\": [\n                        {\n                            \"title\": \"变量定义与命名规则\",\n                            \"content\": \"详细的知识点内容...\"\n                        }\n                    ]\n                }\n            ]\n        }\n    ]\n}"
}
```

**失败响应 (HTTP 400)**
```json
{
    "status": "failure",
    "value": "requirement_disambiguation" // 或 resource_fetching, outline_generation, filling
}
```

**参数错误响应 (HTTP 400)**
```json
{
    "status": "error",
    "message": "请提供学习需求"
}
```

**异常响应 (HTTP 500)**
```jsonFWINDOWS
{
    "status": "error", 
    "message": "具体错误信息"
}
```

#### 工作流程
1. **需求消歧** (Requirement Disambiguation) - 解析用户需求，生成搜索关键词
2. **资源获取** (Resource Fetching) - 基于关键词搜索相关学习资源
3. **大纲生成** (Outline Generation) - 生成结构化学习大纲
4. **内容填充** (Content Filling) - 为每个知识点生成详细内容
5. **格式美化** (可选) - 将内容转换为Markdown格式

#### 执行时间
- **预估时间**: 3-8分钟（取决于知识点数量）
- **实际测试**: 约4-6分钟

#### 返回数据结构
返回的JSON包含完整的书籍结构：
```json
{
    "title": "书籍标题",
    "chapters": [
        {
            "title": "章节标题",
            "topics": [
                {
                    "title": "主题标题", 
                    "knowledges": [
                        {
                            "title": "知识点标题",
                            "content": "详细的知识点内容（通常1000-3000字）"
                        }
                    ]
                }
            ]
        }
    ]
}
```

---

## 前端集成示例

### JavaScript/TypeScript 示例

#### Teacher API 调用
```javascript
// 使用 fetch API
async function askTeacher(question) {
    try {
        const response = await fetch('http://127.0.0.1:8000/get_answer/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                start_message: question
            })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            return {
                success: true,
                answer: data.answer
            };
        } else {
            return {
                success: false,
                error: data.error || data.message
            };
        }
    } catch (error) {
        return {
            success: false,
            error: '网络请求失败: ' + error.message
        };
    }
}

// 使用示例
const result = await askTeacher("什么是Python的列表推导式？");
if (result.success) {
    console.log("AI回答：", result.answer);
} else {
    console.log("错误：", result.error);
}
```

#### Refbook API 调用
```javascript
// 使用 axios
import axios from 'axios';

async function generateBook(learningTopic) {
    try {
        const response = await axios.post('http://127.0.0.1:8000/get_book/', {
            start_message: learningTopic
        }, {
            timeout: 600000, // 10分钟超时
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.data.status === 'success') {
            // 解析返回的JSON字符串
            const bookData = JSON.parse(response.data.value);
            return {
                success: true,
                book: bookData
            };
        } else {
            return {
                success: false,
                error: response.data.value
            };
        }
    } catch (error) {
        return {
            success: false,
            error: '生成失败: ' + error.message
        };
    }
}

// 使用示例
const result = await generateBook("我想学习JavaScript异步编程");
if (result.success) {
    console.log("生成的书籍：", result.book.title);
    console.log("章节数量：", result.book.chapters.length);
    
    // 遍历章节内容
    result.book.chapters.forEach((chapter, index) => {
        console.log(`第${index + 1}章: ${chapter.title}`);
        chapter.topics.forEach((topic, topicIndex) => {
            console.log(`  主题${topicIndex + 1}: ${topic.title}`);
            topic.knowledges.forEach((knowledge, knowledgeIndex) => {
                console.log(`    知识点${knowledgeIndex + 1}: ${knowledge.title}`);
                console.log(`    内容长度: ${knowledge.content.length}字符`);
            });
        });
    });
} else {
    console.log("生成失败：", result.error);
}
```

### React 组件示例

```tsx
import React, { useState } from 'react';

interface TeacherResponse {
    success: boolean;
    answer?: string;
    error?: string;
}

const TeacherChat: React.FC = () => {
    const [question, setQuestion] = useState('');
    const [answer, setAnswer] = useState('');
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!question.trim()) return;

        setLoading(true);
        try {
            const response = await fetch('http://127.0.0.1:8000/get_answer/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    start_message: question
                })
            });

            const data = await response.json();
            
            if (data.status === 'success') {
                setAnswer(data.answer);
            } else {
                setAnswer('回答生成失败：' + (data.error || data.message));
            }
        } catch (error) {
            setAnswer('请求失败：' + error.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="teacher-chat">
            <form onSubmit={handleSubmit}>
                <textarea
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="请输入您的问题..."
                    rows={4}
                    disabled={loading}
                />
                <button type="submit" disabled={loading || !question.trim()}>
                    {loading ? '生成中...' : '提问'}
                </button>
            </form>
            
            {answer && (
                <div className="answer">
                    <h3>AI回答：</h3>
                    <pre style={{ whiteSpace: 'pre-wrap' }}>{answer}</pre>
                </div>
            )}
        </div>
    );
};
```

---

## 错误处理

### 常见错误类型

#### Teacher API 错误
| 错误值 | 描述 | 处理建议 |
|--------|------|----------|
| `assistant` | 最终答案生成失败 | 重试请求或检查问题复杂度 |
| `null` | 初始解决方案生成失败 | 检查问题格式，重试请求 |

#### Refbook API 错误
| 错误值 | 描述 | 处理建议 |
|--------|------|----------|
| `requirement_disambiguation` | 需求消歧失败 | 检查学习需求描述是否清晰 |
| `resource_fetching` | 资源获取失败 | 网络问题或搜索关键词问题 |
| `outline_generation` | 大纲生成失败 | 重试或简化学习需求 |
| `filling` | 内容填充失败 | 知识点过多或API限制 |

### 重试策略建议
```javascript
async function apiCallWithRetry(apiCall, maxRetries = 3) {
    for (let i = 0; i < maxRetries; i++) {
        try {
            const result = await apiCall();
            if (result.success) {
                return result;
            }
            
            // 如果是最后一次重试，返回失败结果
            if (i === maxRetries - 1) {
                return result;
            }
            
            // 等待后重试
            await new Promise(resolve => setTimeout(resolve, 2000 * (i + 1)));
        } catch (error) {
            if (i === maxRetries - 1) {
                return { success: false, error: error.message };
            }
            await new Promise(resolve => setTimeout(resolve, 2000 * (i + 1)));
        }
    }
}
```

---

## 性能优化建议

### 1. 请求超时设置
```javascript
// 推荐超时设置
const timeouts = {
    teacher: 300000,   // 5分钟
    refbook: 600000    // 10分钟
};
```

### 2. 用户体验优化
```javascript
// 显示进度提示
const progressMessages = {
    teacher: [
        "正在分析问题...",
        "AI老师正在思考...", 
        "正在优化答案...",
        "即将完成..."
    ],
    refbook: [
        "正在分析学习需求...",
        "正在收集学习资源...",
        "正在生成学习大纲...",
        "正在填充详细内容...",
        "正在整理最终内容..."
    ]
};
```

### 3. 缓存策略
```javascript
// 本地缓存相同问题的结果
const cache = new Map();

function getCacheKey(type, message) {
    return `${type}:${message.trim().toLowerCase()}`;
}

async function cachedApiCall(type, message, apiCall) {
    const key = getCacheKey(type, message);
    
    if (cache.has(key)) {
        return cache.get(key);
    }
    
    const result = await apiCall();
    if (result.success) {
        cache.set(key, result);
    }
    
    return result;
}
```

---

## 监控与日志

### 服务器日志格式
```
2025-07-26 04:16:11,686 - INFO - 📝 Refbook接收到需求: 我想学习Python基础变量和数据类型...
2025-07-26 04:16:11,686 - INFO - 🚀 开始Refbook工作流
2025-07-26 04:16:11,686 - INFO - 🔍 步骤1: 需求消歧中...
2025-07-26 04:16:18,241 - INFO - ✅ 需求消歧完成
2025-07-26 04:19:27,892 - INFO - 🎉 Refbook工作流完成
```

### 前端监控建议
```javascript
// API调用统计
const apiStats = {
    teacher: { total: 0, success: 0, failure: 0 },
    refbook: { total: 0, success: 0, failure: 0 }
};

function logApiCall(type, success, duration) {
    apiStats[type].total++;
    if (success) {
        apiStats[type].success++;
    } else {
        apiStats[type].failure++;
    }
    
    console.log(`API调用统计 - ${type}:`, {
        成功率: `${((apiStats[type].success / apiStats[type].total) * 100).toFixed(1)}%`,
        总调用: apiStats[type].total,
        本次耗时: `${duration}ms`
    });
}
```

---

## 部署说明

### 生产环境配置
```bash
# 环境变量配置
export DJANGO_SETTINGS_MODULE=server.settings
export OPENAI_API_KEY=your_openai_api_key

# 启动服务
gunicorn server.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

### Docker 部署示例
```dockerfile
FROM python:3.11

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["gunicorn", "server.wsgi:application", "--bind", "0.0.0.0:8000"]
```

---

## 联系信息

- **项目仓库**: refbook-backend
- **分支**: developing-7
- **技术栈**: Django 5.2.4 + OpenAI Agents SDK + Python 3.11.13

如有问题，请联系后端开发团队。

---

*最后更新时间: 2025年7月26日*
