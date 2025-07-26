from django.http import JsonResponse, HttpRequest
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import asyncio
import logging
import time
from concurrent.futures import ThreadPoolExecutor

from agent.refbook.workflow import run_workflow

# 配置日志
logging.basicConfig(level=logging.INFO)

# Create your views here.
@csrf_exempt
@require_http_methods(["POST"])
def index(request: HttpRequest) -> JsonResponse:
    """
    根据用户要求start_message执行工作流 返回参考书
    """
    start_time = time.time()
    
    try:
        # 支持JSON和form数据
        if request.content_type == 'application/json':
            try:
                data = json.loads(request.body.decode('utf-8'))
                start_message = data.get('start_message', '')
            except json.JSONDecodeError:
                logging.error("❌ JSON解析错误")
                return JsonResponse({
                    'status': 'error',
                    'message': '请求数据格式错误'
                }, status=400)
        else:
            start_message = request.POST.get('start_message', '')
        
        if not start_message.strip():
            return JsonResponse({
                'status': 'error',
                'message': '请提供学习需求'
            }, status=400)
        
        logging.info(f"📝 Refbook接收到需求: {start_message[:100]}...")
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
                logging.error("❌ Refbook工作流执行超时")
                return JsonResponse({
                    'status': 'failure',
                    'message': '处理时间过长，请稍后重试或简化需求'
                }, status=408)

        processing_time = time.time() - start_time
        logging.info(f"⏱️ 处理时间: {processing_time:.2f}秒")

        if result.status_code == 'success':
            logging.info("✅ Refbook工作流执行成功")
            return JsonResponse({
                'status': 'success',
                'value': result.value,
                'processing_time': f"{processing_time:.2f}秒"
            })
        else:
            logging.error(f"❌ Refbook工作流执行失败: {result.value}")
            return JsonResponse({
                'status': 'failure',
                'value': result.value
            }, status=400)
            
    except Exception as e:
        processing_time = time.time() - start_time
        logging.error(f"❌ Refbook视图异常: {str(e)}, 处理时间: {processing_time:.2f}秒")
        return JsonResponse({
            'status': 'error',
            'message': f'服务器内部错误: {str(e)}'
        }, status=500)
