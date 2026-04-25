from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

import httpx
from agents import Agent, ModelSettings, OpenAIResponsesModel
from openai import AsyncOpenAI


@dataclass
class ProviderConfig:
    name: str
    base_url: str
    api_key: str
    default_model: str
    api_mode: str  # "responses" | "chat_completions"
    alt_urls: List[str]
    extra_headers: Dict[str, str]
    request_timeout_seconds: float
    connect_timeout_seconds: float
    max_retries: int


def load_provider(config_path: Path) -> ProviderConfig:
    data = json.loads(config_path.read_text(encoding="utf-8"))
    active = data.get("active_provider")
    p = data["providers"][active]
    return ProviderConfig(
        name=active,
        base_url=p["base_url"],
        api_key=p["api_key"],
        default_model=p["default_model"],
        api_mode=p.get("api_mode", "responses"),
        alt_urls=p.get("alt_urls", []),
        extra_headers=p.get("extra_headers", {}),
        request_timeout_seconds=float(p.get("request_timeout_seconds", 180)),
        connect_timeout_seconds=float(p.get("connect_timeout_seconds", 30)),
        max_retries=int(p.get("max_retries", 1)),
    )


def create_openai_client(provider: ProviderConfig) -> AsyncOpenAI:
    timeout = httpx.Timeout(
        provider.request_timeout_seconds,
        connect=provider.connect_timeout_seconds,
        read=provider.request_timeout_seconds,
        write=provider.connect_timeout_seconds,
        pool=provider.connect_timeout_seconds,
    )
    return AsyncOpenAI(
        api_key=provider.api_key,
        base_url=provider.base_url,
        timeout=timeout,
        max_retries=provider.max_retries,
    )


def apply_provider_to_agent(agent: Agent, provider: ProviderConfig) -> None:
    """将 provider 配置应用到指定 Agent。

    MVP：优先使用 Responses API（官方推荐，见文档 Models）。
    参考: https://openai.github.io/openai-agents-python/models/
    """

    if provider.api_mode == "responses":
        client = create_openai_client(provider)
        agent.model = OpenAIResponsesModel(model=provider.default_model, openai_client=client)
        # 直接替换为“最小”设置，避免向第三方发送不被支持的参数（如 temperature/top_p）。
        agent.model_settings = ModelSettings(
            extra_headers=provider.extra_headers,
        )
    else:
        # Chat Completions 模式（兼容性更好，支持流式）
        client = create_openai_client(provider)
        from agents import OpenAIChatCompletionsModel

        agent.model = OpenAIChatCompletionsModel(model=provider.default_model, openai_client=client)
        # 第三方提供方可能不支持某些参数，使用最小设置
        agent.model_settings = ModelSettings(
            extra_headers=provider.extra_headers,
        )


