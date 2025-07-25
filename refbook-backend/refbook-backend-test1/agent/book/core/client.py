from openai import AsyncOpenAI

def _get_api_key():
    key = ""
    with open("api_key.txt", "r") as f:
        key = f.read().strip()
    return key

_client = AsyncOpenAI(
    api_key=_get_api_key(),
    timeout=60,
    max_retries=3
)

def get_client():
    return _client