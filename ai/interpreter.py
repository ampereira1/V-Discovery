from __future__ import annotations

from ai.client import LLMClient
from ai.prompts import SYSTEM_PROMPT

from models.connector_type import ConnectorType
from models.filters.vehicle_filter import VehicleFilters
from models.search_intent import SearchIntent
from models.search_request import SearchRequest


class PromptInterpreter:
    """
    Interpreta um pedido em linguagem natural e devolve
    uma SearchIntent.
    """

    def __init__(
        self,
    ) -> None:

        self.client = LLMClient()

    def interpret(
        self,
        request: SearchRequest,
    ) -> SearchIntent:

        response = self.client.chat(

            system_prompt=SYSTEM_PROMPT,

            user_prompt=request.query,

        )
        #print("\n===== RESPOSTA DO LLM =====")
        #print(response)
        #print("===========================\n")
        try:

            filters = VehicleFilters.model_validate_json(
                response,
            )

        except Exception as exc:

            raise ValueError(
                "O LLM devolveu um JSON inválido."
            ) from exc

        return SearchIntent(

            domain=ConnectorType.MARKETPLACE,

            query=request.query,

            filters=filters,

        )

    def parse(self, text: str) -> SearchIntent:
        """Convenience helper used in tests: accept a raw string and
        interpret it into a SearchIntent by building a SearchRequest.
        """
        request = SearchRequest(query=text)
        return self.interpret(request)