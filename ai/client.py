from __future__ import annotations

from openai import OpenAI

from config import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MAX_TOKENS,
    LLM_MODEL,
    LLM_TEMPERATURE,
)


class LLMClient:
    """
    Cliente genérico para comunicar com um LLM compatível
    com a API da OpenAI (LM Studio, OpenRouter, Ollama, etc.).
    """

    def __init__(self) -> None:

        self.client = OpenAI(
            base_url=LLM_BASE_URL,
            api_key=LLM_API_KEY,
        )

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
    ) -> str:
        """
        Envia uma conversa ao LLM e devolve apenas o texto da resposta.
        """

        response = self.client.chat.completions.create(

            model=LLM_MODEL,

            temperature=LLM_TEMPERATURE,

            max_tokens=LLM_MAX_TOKENS,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
        )

        return response.choices[0].message.content or ""