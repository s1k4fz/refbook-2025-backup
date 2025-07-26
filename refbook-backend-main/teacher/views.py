from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import asyncio
import logging
import time
from concurrent.futures import ThreadPoolExecutor

from agent.teacher.workflow import run_workflow

# 配置日志
logging.basicConfig(level=logging.INFO)
 
# Create your views here.
@csrf_exempt
@require_http_methods(["POST"])
def index(request: HttpRequest) -> JsonResponse:
    """
    接收用户发送的问题 调用 Teacher 模块的工作流
    对学生的问题进行回答
    """
    start_time = time.time()
    
    try:
        # 支持JSON和form数据
        if request.content_type == 'application/json':
            try:
                data = json.loads(request.body.decode('utf-8'))
                start_message = data.get('start_message', '学生没有提供问题')
            except json.JSONDecodeError:
                logging.error("❌ JSON解析错误")
                return JsonResponse({
                    'status': 'failure',
                    'error': '请求数据格式错误'
                }, status=400)
        else:
            start_message = request.POST.get('start_message', '学生没有提供问题')
        
        logging.info(f"📝 Teacher接收到问题: {start_message[:100]}...")
        logging.info("🔄 开始处理AI工作流，预计需要5-10分钟，请耐心等待...")
        
        # 使用线程池执行异步workflow，避免阻塞主线程
        def run_async_workflow():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(run_workflow(start_message))
            except Exception as e:
                logging.error(f"❌ 异步工作流执行出错: {str(e)}")
                raise e
            finally:
                loop.close()
        
        # 使用线程池执行，设置合理的超时时间
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(run_async_workflow)
            try:
                # 设置660秒超时（11分钟），比Gunicorn超时时间略短
                result = future.result(timeout=660)
            except TimeoutError:
                logging.error("❌ Teacher工作流执行超时")
                return JsonResponse({
                    'status': 'failure',
                    'error': '处理时间过长，请稍后重试或简化问题'
                }, status=408)

        processing_time = time.time() - start_time
        logging.info(f"⏱️ 处理时间: {processing_time:.2f}秒")

        if result.status_code == 'success':
            logging.info("✅ Teacher工作流执行成功")
            return JsonResponse({
                'status': 'success',
                'answer': result.value,
                'processing_time': f"{processing_time:.2f}秒"
            })
        else:
            logging.error(f"❌ Teacher工作流执行失败: {result.value}")
            return JsonResponse({
                'status': 'failure',
                'error': result.value
            }, status=500)
    
    except Exception as e:
        processing_time = time.time() - start_time
        logging.error(f"❌ Teacher视图发生未知错误: {str(e)}, 处理时间: {processing_time:.2f}秒")
        return JsonResponse({
            'status': 'failure', 
            'error': f'服务器内部错误: {str(e)}'
        }, status=500)
