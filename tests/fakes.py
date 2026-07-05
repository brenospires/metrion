import json


class FakeLLMResponse:
    def __init__(
        self,
        content: str,
        prompt_tokens: int = 3,
        output_tokens: int = 5,
    ) -> None:
        self.content = content
        self.response_metadata = {
            "prompt_eval_count": prompt_tokens,
            "eval_count": output_tokens,
        }


class FakeLLM:
    def __init__(self, content: str | dict) -> None:
        if isinstance(content, dict):
            content = json.dumps(content)
        self.content = content
        self.prompts: list[str] = []

    def invoke(self, prompt: str) -> FakeLLMResponse:
        self.prompts.append(prompt)
        return FakeLLMResponse(self.content)

