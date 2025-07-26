#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GPT-4.1 速率限制优化方案
解决并发调用导致的 rate limit 问题
"""

import asyncio
import time
from typing import Dict, List
from datetime import datetime, timedelta

class RateLimitManager:
    """GPT-4.1 速率限制管理器"""
    
    def __init__(self):
        # GPT-4.1 速率限制 (优化后的设置)
        self.requests_per_minute = 10  # 每分钟最大请求数
        # 移除每日限制，因为实际上没有这个限制
        
        # 请求历史记录
        self.request_history: List[datetime] = []
        
        # 并发控制 - 适度提高并发数
        self.semaphore = asyncio.Semaphore(5)  # 同时最多5个并发请求
        self.min_interval = 3.0  # 减少最小间隔到3秒，每分钟最多20个请求的安全余量
    
    async def acquire_rate_limit(self, agent_name: str = "unknown") -> bool:
        """获取速率限制许可"""
        async with self.semaphore:
            # 清理一分钟之前的记录
            now = datetime.now()
            one_minute_ago = now - timedelta(minutes=1)
            self.request_history = [req_time for req_time in self.request_history if req_time > one_minute_ago]
            
            # 检查每分钟限制
            if len(self.request_history) >= self.requests_per_minute - 2:  # 留2个余量
                wait_time = 60 - (now - self.request_history[0]).total_seconds()
                if wait_time > 0:
                    print(f"⏳ {agent_name} 等待 {wait_time:.1f}秒 以避免速率限制...")
                    await asyncio.sleep(wait_time)
            
            # 确保最小间隔
            if self.request_history:
                time_since_last = (now - self.request_history[-1]).total_seconds()
                if time_since_last < self.min_interval:
                    wait_time = self.min_interval - time_since_last
                    print(f"⏳ {agent_name} 间隔等待 {wait_time:.1f}秒...")
                    await asyncio.sleep(wait_time)
            
            # 记录请求
            self.request_history.append(datetime.now())
            
            print(f"✅ {agent_name} 获得请求许可 (最近1分钟: {len(self.request_history)}/{self.requests_per_minute})")
            return True

# 全局速率限制管理器
global_rate_limiter = RateLimitManager()

async def rate_limited_agent_call(agent_func, *args, agent_name: str = "unknown", **kwargs):
    """包装Agent调用以支持速率限制"""
    
    # 获取速率限制许可
    if not await global_rate_limiter.acquire_rate_limit(agent_name):
        raise Exception(f"Rate limit exceeded for {agent_name}")
    
    try:
        # 执行实际的Agent调用
        result = await agent_func(*args, **kwargs)
        print(f"✅ {agent_name} 调用成功")
        return result
    except Exception as e:
        print(f"❌ {agent_name} 调用失败: {str(e)}")
        # 如果是rate limit错误，额外等待
        if "rate" in str(e).lower() or "limit" in str(e).lower():
            print(f"⚠️  检测到速率限制错误，等待60秒...")
            await asyncio.sleep(60)
        raise

class OptimizedBatchProcessor:
    """优化的批处理器 - 用户友好版本"""
    
    def __init__(self, max_concurrent: int = 3, batch_interval: int = 20):
        self.max_concurrent = max_concurrent  # 适度提高并发数
        self.batch_interval = batch_interval   # 大幅减少批次间隔到20秒
        self.global_semaphore = asyncio.Semaphore(max_concurrent)
    
    async def process_batch(self, items: List, process_func, batch_size: int | None = None):
        """优化的批处理方法"""
        if batch_size is None:
            batch_size = self.max_concurrent
        
        results = []
        total_items = len(items)
        
        for i in range(0, total_items, batch_size):
            batch_items = items[i:i + batch_size]
            print(f"🔄 处理批次 {i//batch_size + 1}, 项目 {i+1}-{min(i + batch_size, total_items)}/{total_items}")
            
            # 串行处理批次内的项目，避免并发冲突
            batch_results = []
            for j, item in enumerate(batch_items):
                try:
                    async with self.global_semaphore:
                        print(f"   处理项目 {i+j+1}/{total_items}...")
                        result = await process_func(item)
                        batch_results.append(result)
                        
                        # 项目间小间隔 - 减少等待时间
                        if j < len(batch_items) - 1:
                            await asyncio.sleep(1)  # 从2秒减少到1秒
                            
                except Exception as e:
                    print(f"   ❌ 项目 {i+j+1} 处理失败: {str(e)}")
                    batch_results.append(None)
            
            results.extend(batch_results)
            
            # 批次间等待
            if i + batch_size < total_items:
                print(f"⏱️  批次完成，等待 {self.batch_interval} 秒后处理下一批次...")
                await asyncio.sleep(self.batch_interval)
        
        return results
