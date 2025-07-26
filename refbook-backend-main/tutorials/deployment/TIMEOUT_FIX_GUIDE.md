# 超时问题修复指南

## 🚨 问题描述

在生产环境中，当处理复杂的 AI 工作流时，可能出现 Gunicorn Worker 超时错误：
```
[CRITICAL] WORKER TIMEOUT (pid:XX)
SystemExit: 1
```

## 🔧 已实施的修复方案

### 1. 增加 Gunicorn 超时时间
- **文件**: `gunicorn.conf.py`
- **修改**: `timeout = 30` → `timeout = 120`
- **说明**: 将超时时间从30秒增加到120秒，适应 AI 工作流的处理时间

### 2. 改进视图的异步处理
- **文件**: `teacher/views.py`, `refbook/views.py`
- **修改内容**:
  - 使用 `ThreadPoolExecutor` 执行异步工作流
  - 添加 660秒（11分钟）的内部超时控制
  - 增强错误处理和日志记录
  - 添加处理时间统计和进度提示

### 3. 更好的错误处理
- **超时错误**: 返回 408 状态码，提示用户稍后重试
- **JSON 解析错误**: 返回 400 状态码，提示数据格式错误
- **内部错误**: 返回 500 状态码，记录详细错误信息

## 📊 性能优化建议

### Gunicorn 配置优化
```python
# 当前配置
timeout = 120          # 工作进程超时时间
workers = cpu_count * 2 + 1  # 工作进程数量
worker_class = "sync"  # 同步工作模式

# 如果仍有超时问题，可以考虑：
timeout = 180          # 进一步增加超时时间
worker_class = "gevent"  # 使用异步工作模式（需安装gevent）
```

### 代码层面优化
1. **缩短 AI 工作流处理时间**:
   - 优化 prompt 长度
   - 减少辩论轮次
   - 使用更快的 OpenAI 模型

2. **实施异步处理**:
   - 考虑使用 Celery 进行后台任务处理
   - 实现请求排队机制

## 🚀 重启服务

修复完成后，需要重启服务使配置生效：

```bash
# 停止现有服务
pkill -f gunicorn

# 重新启动服务
./start_production.sh

# 或者使用 Docker 重启
docker restart refbook-backend
```

## 📝 监控建议

1. **实时监控日志**:
```bash
tail -f /var/log/refbook-backend.log
```

2. **检查处理时间**:
   - 关注响应中的 `processing_time` 字段
   - 如果经常超过 60 秒，考虑进一步优化

3. **监控 Gunicorn 进程**:
```bash
ps aux | grep gunicorn
```

## ✅ 测试验证

修复后可以通过以下方式测试：

1. **简单问题测试**:
```json
{
  "start_message": "什么是Python？"
}
```

2. **复杂问题测试**:
```json
{
  "start_message": "我不会做求y=6x-2的导数的题目，请详细解释微分的概念和计算方法"
}
```

3. **观察日志输出**:
   - 确认没有超时错误
   - 检查处理时间是否合理

## 🔍 故障排除

如果仍然出现超时问题：

1. **检查 OpenAI API 响应时间**
2. **考虑增加更多 worker 进程**
3. **使用异步 worker 类（如 gevent）**
4. **实施请求缓存机制**

---

**最后更新**: 2025年7月26日
