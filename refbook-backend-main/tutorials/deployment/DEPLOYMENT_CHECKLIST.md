# 🚀 Refbook Backend 部署检查清单

## 开发环境检查
- [ ] Python 3.11+ 已安装
- [ ] 虚拟环境已激活
- [ ] 所有依赖包已安装 (`pip install -r requirements.txt`)
- [ ] OpenAI API密钥已配置在 `api_key.txt`
- [ ] 数据库已迁移 (`python manage.py migrate`)

## API配置检查
- [ ] Django应用已注册 (teacher、refbook在INSTALLED_APPS中)
- [ ] URL路由已配置正确
- [ ] CSRF设置已正确配置API端点
- [ ] CORS设置已配置(如果需要)

## 功能验证
- [ ] Teacher API端点 `/get_answer/` 响应正常
- [ ] Refbook API端点 `/get_book/` 响应正常
- [ ] 日志输出正常显示工作流进度
- [ ] 错误处理正确返回错误信息

## 性能检查
- [ ] API响应时间在可接受范围内
- [ ] 内存使用合理
- [ ] 并发请求处理正常
- [ ] 速率限制正常工作

## 安全检查
- [ ] API密钥不在代码中硬编码
- [ ] 敏感信息不在日志中输出
- [ ] 输入验证正常工作
- [ ] 错误信息不泄露敏感信息

## 生产部署考虑
- [ ] 使用生产级WSGI服务器 (Gunicorn/uWSGI)
- [ ] 配置反向代理 (Nginx)
- [ ] 设置SSL/TLS证书
- [ ] 配置环境变量
- [ ] 设置日志轮转
- [ ] 配置监控和健康检查

## 测试验证
```bash
# 启动开发服务器
python manage.py runserver

# 运行API验证工具
python api_guide_validator.py

# 运行单元测试 (如果有)
python manage.py test
```

## 常见问题排查
1. **API密钥错误**: 检查 `api_key.txt` 文件是否存在且包含有效密钥
2. **导入错误**: 确保所有Django应用都在 `INSTALLED_APPS` 中注册
3. **异步错误**: 检查workflow调用是否使用了 `asyncio.run`
4. **CSRF错误**: 确保API视图使用了 `@csrf_exempt` 装饰器
5. **超时错误**: 调整请求超时时间或优化workflow性能
