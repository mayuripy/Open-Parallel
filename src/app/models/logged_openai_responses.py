import json
import os
import traceback
from typing import Any

from openai.types import responses
from pydantic_ai.messages import ModelResponse
from pydantic_ai.models import ModelRequestParameters, ModelSettings
from pydantic_ai.messages import ModelMessage
from pydantic_ai.models.openai import OpenAIResponsesModel, OpenAIResponsesModelSettings


class LoggedOpenAIResponsesModel(OpenAIResponsesModel):
    async def request(
        self,
        messages: list[ModelMessage],
        model_settings: ModelSettings | None,
        model_request_parameters: ModelRequestParameters,
    ) -> ModelResponse:
        self._append_record(
            {
                "event": "request_started",
                "message_count": len(messages),
                "model_name": self.model_name,
            }
        )
        try:
            result = await super().request(messages, model_settings, model_request_parameters)
            self._append_record(
                {
                    "event": "request_succeeded",
                    "provider_response_id": result.provider_response_id,
                    "finish_reason": result.finish_reason,
                }
            )
            return result
        except Exception as e:
            self._append_record(
                {
                    "event": "request_failed",
                    "error_type": type(e).__name__,
                    "error": str(e),
                    "traceback": traceback.format_exc(),
                }
            )
            raise

    def _process_response(
        self,
        response: responses.Response,
        model_settings: OpenAIResponsesModelSettings,
        model_request_parameters: ModelRequestParameters,
    ) -> ModelResponse:
        model_response = super()._process_response(response, model_settings, model_request_parameters)
        self._append_response_log(response, model_response)
        return model_response

    def _log_path(self) -> str:
        from src.app.settings import get_settings
        settings = get_settings()
        if settings.pydantic_ai_response_log:
            return settings.pydantic_ai_response_log
        return os.path.join(os.getcwd(), "pydantic_ai_response.jsonl")

    def _append_record(self, record: dict[str, Any]) -> None:
        record.setdefault("logger", "LoggedOpenAIResponsesModel")
        try:
            with open(self._log_path(), "a", encoding="utf-8") as f:
                f.write(json.dumps(record, default=str))
                f.write("\n")
        except Exception:
            pass

    def _append_response_log(self, response: responses.Response, model_response: ModelResponse) -> None:
        record = {
            "mode": "responses",
            "provider": self._provider.name,
            "model_name": response.model,
            "response_id": response.id,
            "finish_reason": (
                response.incomplete_details.reason if response.incomplete_details else response.status
            ),
            "response": model_response.model_dump(mode="json"),
            "raw_response": response.model_dump(mode="json"),
        }
        self._append_record(record)
