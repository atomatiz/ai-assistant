import unittest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi import WebSocket
from redis import Redis
from services.ai import (
    rate_limit_data,
    handle_rate_limit,
    query_ai,
    summarize_file_data,
    generate_context_messages,
    handle_beginning_conversation,
    handle_send_message,
    handle_switch_model,
    generate_initial_conversation,
    handle_set_current_model,
    handle_current_model,
)
from models.context import Context
from models.message import Message
from constants.ai import (
    AI_MODELS,
    AI_QUERY_MODELS,
    GEMINI_CONTEXT_MESSAGE_KEYS,
    GEMINI_ROLES,
    GPT_CONTEXT_MESSAGE_KEYS,
    GPT_ROLES,
)
from constants.base import RATE_LIMIT_COUNT, SYSTEM_ROLES
from constants.i18n import TRANSLATION_KEYS
from constants.redis import AI_REDIS_DATA_KEYS, CONTEXT_EXPIRE_TIME
from constants.websocket import AI_WS_MESSAGE_TYPE, AI_WS_SEND_KEYS


class TestAIService(unittest.TestCase):

    def setUp(self):
        rate_limit_data.clear()

    @patch("services.ai.time.time")
    @patch("services.ai.uuid.uuid4")
    async def test_handle_rate_limit_under_limit(self, mock_uuid, mock_time):
        mock_time.return_value = 1000
        mock_uuid.return_value = "test-uuid"
        mock_websocket = AsyncMock(spec=WebSocket)
        mock_redis = AsyncMock(spec=Redis)

        context_data = Context(
            id="test-context", messages=[], current_model=AI_MODELS.CHATGPT.value
        ).json()
        await handle_rate_limit(
            websocket=mock_websocket,
            locale="en",
            device_id="test-device",
            context_key="test-key",
            context_data=context_data,
            redis=mock_redis,
        )
        self.assertEqual(len(rate_limit_data["test-device"]), 1)
        mock_websocket.send_json.assert_not_called()
        mock_redis.set.assert_not_called()
        mock_websocket.close.assert_not_called()

    @patch("services.ai.time.time")
    @patch("services.ai.uuid.uuid4")
    @patch("services.ai.t")
    async def test_handle_rate_limit_over_limit(self, mock_t, mock_uuid, mock_time):
        mock_time.return_value = 1000
        mock_uuid.return_value = "test-uuid"
        mock_t.return_value = "Rate limit message"
        mock_websocket = AsyncMock(spec=WebSocket)
        mock_redis = AsyncMock(spec=Redis)
        context_data = Context(
            id="test-context", messages=[], current_model=AI_MODELS.CHATGPT.value
        ).json()
        rate_limit_data["test-device"] = [999] * RATE_LIMIT_COUNT
        await handle_rate_limit(
            websocket=mock_websocket,
            locale="en",
            device_id="test-device",
            context_key="test-key",
            context_data=context_data,
            redis=mock_redis,
        )
        self.assertEqual(len(rate_limit_data["test-device"]), RATE_LIMIT_COUNT + 1)
        mock_websocket.send_json.assert_called_once()
        mock_redis.set.assert_called_once()
        mock_websocket.close.assert_called_once()
        mock_t.assert_called_once_with("en", TRANSLATION_KEYS.RATE_LIMIT.value)

    @patch("services.ai.openai.chat.completions.create")
    async def test_query_ai_chatgpt(self, mock_openai_create):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "ChatGPT response"
        mock_openai_create.return_value = mock_response
        mock_redis = AsyncMock(spec=Redis)
        with patch(
            "services.ai.generate_context_messages", new_callable=AsyncMock
        ) as mock_generate_context:
            mock_generate_context.return_value = [
                {"role": "system", "content": "System prompt"}
            ]
            result = await query_ai(
                prompt="Test prompt",
                model=AI_MODELS.CHATGPT.value,
                context_key="test-key",
                redis=mock_redis,
            )
            self.assertEqual(result, "ChatGPT response")
            mock_generate_context.assert_called_once_with(
                model=AI_MODELS.CHATGPT.value, context_key="test-key", redis=mock_redis
            )
            mock_openai_create.assert_called_once()

    @patch("services.ai.genai.GenerativeModel")
    async def test_query_ai_gemini(self, mock_generative_model_class):
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Gemini response"
        mock_model.generate_content.return_value = mock_response
        mock_generative_model_class.return_value = mock_model
        mock_redis = AsyncMock(spec=Redis)
        with patch(
            "services.ai.generate_context_messages", new_callable=AsyncMock
        ) as mock_generate_context:
            mock_generate_context.return_value = []
            result = await query_ai(
                prompt="Test prompt",
                model=AI_MODELS.GEMINI.value,
                context_key="test-key",
                redis=mock_redis,
            )
            self.assertEqual(result, "Gemini response")
            mock_generate_context.assert_called_once_with(
                model=AI_MODELS.GEMINI.value, context_key="test-key", redis=mock_redis
            )
            mock_generative_model_class.assert_called_once_with(
                model_name=AI_QUERY_MODELS.GEMINI.value
            )
            mock_model.generate_content.assert_called_once()

    async def test_query_ai_unsupported_model(self):
        result = await query_ai(
            prompt="Test prompt",
            model="unsupported_model",
            context_key="test-key",
            redis=AsyncMock(spec=Redis),
        )
        self.assertIsNone(result)

    @patch("services.ai.openai.chat.completions.create")
    def test_summarize_file_data_chatgpt(self, mock_openai_create):
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "ChatGPT summary"
        mock_openai_create.return_value = mock_response
        result = summarize_file_data(
            model=AI_MODELS.CHATGPT.value, prompt="Summarize this file"
        )
        self.assertEqual(result, "ChatGPT summary")
        mock_openai_create.assert_called_once()

    @patch("services.ai.genai.GenerativeModel")
    def test_summarize_file_data_gemini(self, mock_generative_model_class):
        mock_model = MagicMock()
        mock_response = MagicMock()
        mock_response.text = "Gemini summary"
        mock_model.generate_content.return_value = mock_response
        mock_generative_model_class.return_value = mock_model
        result = summarize_file_data(
            model=AI_MODELS.GEMINI.value, prompt="Summarize this file"
        )
        self.assertEqual(result, "Gemini summary")
        mock_generative_model_class.assert_called_once_with(
            model_name=AI_QUERY_MODELS.GEMINI.value
        )
        mock_model.generate_content.assert_called_once()

    def test_summarize_file_data_unsupported_model(self):
        result = summarize_file_data(
            model="unsupported_model", prompt="Summarize this file"
        )
        self.assertIsNone(result)

    async def test_generate_context_messages_chatgpt(self):
        mock_redis = AsyncMock(spec=Redis)
        context = Context(
            id="test-context",
            messages=[
                Message(id="1", prompt=f"{SYSTEM_ROLES.USER.value}: User message"),
                Message(id="2", prompt=f"{SYSTEM_ROLES.AI.value}: AI response"),
            ],
            current_model=AI_MODELS.CHATGPT.value,
        )
        mock_redis.get.return_value = context.json()
        result = await generate_context_messages(
            model=AI_MODELS.CHATGPT.value, context_key="test-key", redis=mock_redis
        )
        expected = [
            {
                f"{GPT_CONTEXT_MESSAGE_KEYS.ROLE.value}": GPT_ROLES.SYSTEM.value,
                f"{GPT_CONTEXT_MESSAGE_KEYS.CONTENT.value}": GPT_DEFAULT_CONTENT,
            },
            {
                f"{GPT_CONTEXT_MESSAGE_KEYS.ROLE.value}": GPT_ROLES.USER.value,
                f"{GPT_CONTEXT_MESSAGE_KEYS.CONTENT.value}": "User message",
            },
            {
                f"{GPT_CONTEXT_MESSAGE_KEYS.ROLE.value}": GPT_ROLES.ASSISTANT.value,
                f"{GPT_CONTEXT_MESSAGE_KEYS.CONTENT.value}": "AI response",
            },
        ]
        self.assertEqual(result, expected)
        mock_redis.get.assert_called_once_with("test-key")

    async def test_generate_context_messages_gemini(self):
        mock_redis = AsyncMock(spec=Redis)
        context = Context(
            id="test-context",
            messages=[
                Message(id="1", prompt=f"{SYSTEM_ROLES.USER.value}: User message"),
                Message(id="2", prompt=f"{SYSTEM_ROLES.AI.value}: AI response"),
            ],
            current_model=AI_MODELS.GEMINI.value,
        )
        mock_redis.get.return_value = context.json()
        result = await generate_context_messages(
            model=AI_MODELS.GEMINI.value, context_key="test-key", redis=mock_redis
        )
        expected = [
            {
                f"{GEMINI_CONTEXT_MESSAGE_KEYS.ROLE.value}": GEMINI_ROLES.USER.value,
                f"{GEMINI_CONTEXT_MESSAGE_KEYS.PARTS.value}": ["User message"],
            },
            {
                f"{GEMINI_CONTEXT_MESSAGE_KEYS.ROLE.value}": GEMINI_ROLES.MODEL.value,
                f"{GEMINI_CONTEXT_MESSAGE_KEYS.PARTS.value}": ["AI response"],
            },
        ]
        self.assertEqual(result, expected)
        mock_redis.get.assert_called_once_with("test-key")

    @patch("services.ai.uuid.uuid4")
    @patch("services.ai.t")
    async def test_handle_beginning_conversation(self, mock_t, mock_uuid):
        mock_uuid.return_value = "test-uuid"
        mock_t.return_value = "Welcome message"
        mock_websocket = AsyncMock(spec=WebSocket)
        mock_redis = AsyncMock(spec=Redis)
        context = Context(
            id="test-context", messages=[], current_model=AI_MODELS.CHATGPT.value
        )
        await handle_beginning_conversation(
            websocket=mock_websocket,
            locale="en",
            context_key="test-key",
            context_data=context,
            redis=mock_redis,
        )
        mock_websocket.send_json.assert_called_once()
        mock_redis.set.assert_called_once_with(
            "test-key", context.json(), ex=CONTEXT_EXPIRE_TIME
        )
        mock_t.assert_called_once()

    @patch("services.ai.query_ai")
    @patch("services.ai.uuid.uuid4")
    async def test_handle_send_message(self, mock_uuid, mock_query_ai):
        mock_uuid.side_effect = ["msg-uuid", "resp-uuid"]
        mock_query_ai.return_value = "AI response"
        mock_websocket = AsyncMock(spec=WebSocket)
        mock_redis = AsyncMock(spec=Redis)
        data = {"prompt": "User message"}
        await handle_send_message(
            websocket=mock_websocket,
            locale="en",
            context_key="test-key",
            data=data,
            redis=mock_redis,
        )
        self.assertEqual(mock_websocket.send_json.call_count, 2)
        self.assertEqual(mock_redis.set.call_count, 2)
        mock_query_ai.assert_called_once_with(
            prompt="User message",
            model=AI_MODELS.CHATGPT.value,
            context_key="test-key",
            redis=mock_redis,
        )

    @patch("services.ai.uuid.uuid4")
    @patch("services.ai.t")
    async def test_handle_switch_model(self, mock_t, mock_uuid):
        mock_uuid.return_value = "test-uuid"
        mock_t.return_value = "Model switched message"
        mock_websocket = AsyncMock(spec=WebSocket)
        mock_redis = AsyncMock(spec=Redis)
        context = Context(
            id="test-context", messages=[], current_model=AI_MODELS.CHATGPT.value
        )
        mock_redis.get.return_value = context.json()
        data = {"model": AI_MODELS.GEMINI.value}
        await handle_switch_model(
            websocket=mock_websocket,
            locale="en",
            context_key="test-key",
            data=data,
            redis=mock_redis,
        )
        mock_websocket.send_json.assert_called_once()
        mock_redis.set.assert_called_once()
        mock_t.assert_called_once()
        context_arg = mock_redis.set.call_args[0][1]
        updated_context = Context.parse_raw(context_arg)
        self.assertEqual(updated_context.current_model, AI_MODELS.GEMINI.value)

    @patch("services.ai.uuid.uuid4")
    @patch("services.ai.t")
    async def test_generate_initial_conversation(self, mock_t, mock_uuid):
        mock_uuid.return_value = "test-uuid"
        mock_t.side_effect = ["Welcome message", "Model name"]
        mock_websocket = AsyncMock(spec=WebSocket)
        mock_redis = AsyncMock(spec=Redis)
        await generate_initial_conversation(
            websocket=mock_websocket,
            locale="en",
            context_key="test-key",
            redis=mock_redis,
        )
        self.assertEqual(mock_websocket.send_json.call_count, 1)
        mock_redis.set.assert_called_once()
        self.assertEqual(mock_t.call_count, 2)

    async def test_handle_set_current_model(self):
        mock_redis = AsyncMock(spec=Redis)
        context = Context(
            id="test-context", messages=[], current_model=AI_MODELS.CHATGPT.value
        )
        mock_redis.get.return_value = context.json()
        await handle_set_current_model(
            context_key="test-key", data=AI_MODELS.GEMINI.value, redis=mock_redis
        )
        mock_redis.get.assert_called_once_with("test-key")
        mock_redis.set.assert_called_once()
        context_arg = mock_redis.set.call_args[0][1]
        updated_context = Context.parse_raw(context_arg)
        self.assertEqual(updated_context.current_model, AI_MODELS.GEMINI.value)

    async def test_handle_current_model(self):
        mock_websocket = AsyncMock(spec=WebSocket)
        mock_redis = AsyncMock(spec=Redis)
        context = Context(
            id="test-context", messages=[], current_model=AI_MODELS.CHATGPT.value
        )
        mock_redis.get.return_value = context.json()
        await handle_current_model(
            websocket=mock_websocket, context_key="test-key", redis=mock_redis
        )
        mock_redis.get.assert_called_once_with("test-key")
        mock_websocket.send_json.assert_called_once_with(
            {
                f"{AI_WS_SEND_KEYS.TYPE.value}": AI_WS_MESSAGE_TYPE.CURRENT_MODEL.value,
                f"{AI_WS_SEND_KEYS.DATA.value}": {
                    f"{AI_REDIS_DATA_KEYS.CURRENT_MODEL.value}": AI_MODELS.CHATGPT.value
                },
            }
        )


if __name__ == "__main__":
    unittest.main()
