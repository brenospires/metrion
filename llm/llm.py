import time
import requests
import subprocess
from config.settings import LLM_MODEL
from langchain_ollama import ChatOllama

OLLAMA_URL = "http://localhost:11434"

def _is_ollama_running(timeout: int = 2) -> bool:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=timeout)
        return r.status_code == 200
    except requests.RequestException:
        return False

def _start_ollama(wait_seconds: int = 10) -> None:
    subprocess.Popen(
        ["ollama", "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    start = time.time()
    while time.time() - start < wait_seconds:
        if _is_ollama_running(timeout=1):
            return
        
        time.sleep(0.5)

    raise TimeoutError("Ollama did not start within the waiting limit.")

def get_llm():

    if not _is_ollama_running():
        _start_ollama()

    return ChatOllama(model=LLM_MODEL, temperature=0)

def get_ollama_context_length(model: str = "qwen3:8b") -> int | None:
    response = requests.post(
        f"{OLLAMA_URL}/api/show",
        json={"model": model},
        timeout=10,
    )

    response.raise_for_status()
    data = response.json()

    model_info = data.get("model_info", {})

    return (
        model_info.get("qwen3.context_length")
        or model_info.get("general.context_length")
    )
