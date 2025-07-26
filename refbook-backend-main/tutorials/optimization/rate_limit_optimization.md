# GPT-4.1 速率限制优化方案

## 问题分析

### 当前GPT-4.1使用情况
**Refbook模块 (3个代理):**
- `resource_fetching_agent`: 每次workflow调用1次
- `outline_generation_agent`: 每次workflow调用1次  
- `filling_agent`: 每次workflow调用N次 (N=知识点数量，通常10-50个)

**Teacher模块 (3个代理):**
- `solution_agent`: 每次workflow调用3次 (初始+2轮辩论)
- `suggestion_agent`: 每次workflow调用2次 (2轮辩论)
- `assistant_agent`: 每次workflow调用1次 (最终总结)

### 速率限制挑战
- GPT-4.1 限制: **每分钟最多10个请求**
- 两个workflow同时运行时的冲突
- Refbook的批量知识点填充是主要瓶颈

## 优化方案

### 1. 全局速率限制管理器 (`RateLimitManager`)

#### 核心参数调整
```python
requests_per_minute = 10      # 每分钟最大请求数
min_interval = 6.5           # 请求间最小间隔6.5秒 (预留余量)
semaphore = asyncio.Semaphore(3)  # 最多3个并发请求
```

#### 智能等待策略
- **每分钟限制**: 动态监控最近1分钟的请求，超限时自动等待
- **最小间隔**: 确保请求间至少6.5秒间隔
- **并发控制**: 通过Semaphore限制同时进行的请求数

### 2. Refbook Workflow 优化

#### 批处理策略调整
```python
# 原配置 (容易触发rate limit)
batch_size = 10              # ❌ 每批10个
batch_interval = 60          # ❌ 1分钟间隔
concurrent = asyncio.gather  # ❌ 完全并发

# 新配置 (rate limit友好)
max_concurrent = 2           # ✅ 降低到2个并发
batch_interval = 120         # ✅ 增加到2分钟间隔  
batch_size = 2              # ✅ 每批仅2个
processing = 串行处理        # ✅ 批内串行，批间并行
```

#### 优化效果
- **并发冲突**: 从10个并发降低到2个
- **间隔时间**: 从1分钟增加到2分钟
- **失败容错**: 70%成功率阈值，提高稳定性

### 3. Teacher Workflow 优化

#### 辩论流程调整
```python
# 原流程 (可能并发冲突)
await _generate_solution(suggestion_agent)    # ❌ 立即执行
await _generate_solution(solution_agent)      # ❌ 立即执行

# 新流程 (有序执行)
await _generate_solution(suggestion_agent)    # ✅ 先执行建议代理
await asyncio.sleep(10)                       # ✅ 等待10秒
await _generate_solution(solution_agent)      # ✅ 再执行解决方案代理
await asyncio.sleep(30)                       # ✅ 轮次间等待30秒
```

### 4. 智能重试机制

#### 递增等待策略
```python
# Refbook: 递增等待
wait_time = (attempt + 1) * 10  # 10s, 20s, 30s

# Teacher: 更长等待  
wait_time = (attempt + 1) * 15  # 15s, 30s, 45s
```

#### Rate Limit错误特殊处理
```python
if "rate" in str(e).lower() or "limit" in str(e).lower():
    await asyncio.sleep(60)  # 检测到rate limit错误时额外等待60秒
```

## 并发数量计算

### 理论最大并发
- 每分钟10个请求 ÷ 60秒 = 每6秒1个请求
- 考虑安全余量: 每6.5秒1个请求
- 同时允许最多3个请求在处理中

### 实际分配策略

#### 单独运行 Refbook
- 批处理: 每批2个知识点
- 间隔: 批内串行 + 批间2分钟
- 预估: 20个知识点约需10-15分钟

#### 单独运行 Teacher  
- 顺序执行: 6个API调用串行
- 间隔: 调用间10-30秒
- 预估: 总计约需5-8分钟

#### 同时运行两个Workflow
- 全局并发限制: 最多3个
- 智能调度: 自动排队和等待
- 预估: 总时间延长20-30%

## 监控和日志

### 实时监控指标
```
✅ {agent_name} 获得请求许可 (今日: 45/200, 最近1分钟: 3/10)
⏳ filling_agent 等待 12.3秒 以避免速率限制...
✅ solution_agent 调用成功
```

### 批处理进度
```
🔄 处理批次 1, 项目 1-2/15
   处理项目 1/15...
✅ 完成知识点填充: 13/15 成功  
```

## 测试验证

### 验证方法
1. **单workflow测试**: 分别测试refbook和teacher
2. **并发测试**: 同时运行两个workflow
3. **压力测试**: 大量知识点的refbook生成
4. **错误恢复测试**: 模拟rate limit错误

### 期望结果
- ✅ 零rate limit错误
- ✅ 95%以上成功率  
- ✅ 可预测的执行时间
- ✅ 优雅的错误处理

## 使用建议

### 开发阶段
- 使用较小的测试用例
- 监控日志输出
- 根据API响应调整参数

### 生产环境
- 考虑错峰使用
- 设置告警监控
- 定期检查API配额使用情况

### 扩展性考虑
- 如需更高并发，考虑升级API tier
- 监控每日配额使用情况
- 根据业务需求动态调整参数

通过以上优化方案，可以有效避免GPT-4.1的rate limit问题，确保refbook和teacher workflow能够稳定、可靠地同时运行。
