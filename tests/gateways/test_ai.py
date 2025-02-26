import unittest
from unittest.mock import patch, AsyncMock
from fastapi import WebSocket, WebSocketDisconnect
from redis.asyncio import Redis
from gateways.ai import websocket_endpoint
from constants.websocket import AI_WS_ACTION_TYPE, WS_KEYS


class TestAIGateway(unittest.TestCase):

    async def asyncSetUp(self):
        self.mock_websocket = AsyncMock(spec=WebSocket)
        self.mock_redis = AsyncMock(spec=Redis)
        self.locale = "en"
        self.device_id = "test-device"
        self.context_key = f"{WS_KEYS.CONTEXT.value}:{self.device_id}"
        self.context_data = (
            '{"id": "test-context", "messages": [], "current_model": "chatgpt"}'
        )

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.generate_initial_conversation")
    async def test_websocket_endpoint_new_context(
        self, mock_generate_initial, mock_ws_manager
    ):
        await self.asyncSetUp()
        self.mock_redis.get.return_value = None
        self.mock_websocket.receive_json.side_effect = WebSocketDisconnect()
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        mock_ws_manager.connect.assert_called_once_with(
            self.mock_websocket, self.device_id
        )
        self.mock_redis.get.assert_called_once_with(self.context_key)
        mock_generate_initial.assert_called_once_with(
            websocket=self.mock_websocket,
            locale=self.locale,
            context_key=self.context_key,
            redis=self.mock_redis,
        )
        mock_ws_manager.disconnect.assert_called_once_with(self.device_id)

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.handle_beginning_conversation")
    async def test_websocket_endpoint_existing_context(
        self, mock_handle_beginning, mock_ws_manager
    ):
        await self.asyncSetUp()
        self.mock_redis.get.return_value = self.context_data
        self.mock_websocket.receive_json.side_effect = WebSocketDisconnect()
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        mock_ws_manager.connect.assert_called_once_with(
            self.mock_websocket, self.device_id
        )
        self.mock_redis.get.assert_called_once_with(self.context_key)
        mock_handle_beginning.assert_called_once_with(
            websocket=self.mock_websocket,
            locale=self.locale,
            context_key=self.context_key,
            context_data=self.context_data,
            redis=self.mock_redis,
        )
        mock_ws_manager.disconnect.assert_called_once_with(self.device_id)

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.handle_rate_limit")
    @patch("gateways.ai.handle_send_message")
    async def test_websocket_endpoint_send_message(
        self, mock_handle_send, mock_handle_rate_limit
    ):
        await self.asyncSetUp()
        self.mock_redis.get.return_value = self.context_data
        self.mock_websocket.receive_json.side_effect = [
            {
                f"{WS_KEYS.ACTION.value}": AI_WS_ACTION_TYPE.SEND_MESSAGE.value,
                "prompt": "Test message",
            },
            WebSocketDisconnect(),
        ]
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        mock_handle_rate_limit.assert_called_once_with(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            context_key=self.context_key,
            context_data=self.context_data,
            redis=self.mock_redis,
        )
        mock_handle_send.assert_called_once_with(
            websocket=self.mock_websocket,
            locale=self.locale,
            context_key=self.context_key,
            data={
                "action": AI_WS_ACTION_TYPE.SEND_MESSAGE.value,
                "prompt": "Test message",
            },
            redis=self.mock_redis,
        )

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.handle_switch_model")
    async def test_websocket_endpoint_switch_model(self, mock_handle_switch):
        # Setup
        await self.asyncSetUp()
        self.mock_redis.get.return_value = self.context_data
        self.mock_websocket.receive_json.side_effect = [
            {
                f"{WS_KEYS.ACTION.value}": AI_WS_ACTION_TYPE.SWITCH_MODEL.value,
                "model": "gemini",
            },
            WebSocketDisconnect(),
        ]
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        mock_handle_switch.assert_called_once_with(
            websocket=self.mock_websocket,
            locale=self.locale,
            context_key=self.context_key,
            data={"action": AI_WS_ACTION_TYPE.SWITCH_MODEL.value, "model": "gemini"},
            redis=self.mock_redis,
        )

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.generate_initial_conversation")
    async def test_websocket_endpoint_new_context_action(self, mock_generate_initial):
        await self.asyncSetUp()
        self.mock_redis.get.return_value = self.context_data
        self.mock_websocket.receive_json.side_effect = [
            {f"{WS_KEYS.ACTION.value}": AI_WS_ACTION_TYPE.NEW_CONTEXT.value},
            WebSocketDisconnect(),
        ]
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        self.assertEqual(mock_generate_initial.call_count, 2)
        mock_generate_initial.assert_called_with(
            websocket=self.mock_websocket,
            locale=self.locale,
            context_key=self.context_key,
            redis=self.mock_redis,
        )

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.handle_set_current_model")
    async def test_websocket_endpoint_set_current_model(self, mock_handle_set):
        await self.asyncSetUp()
        self.mock_redis.get.return_value = self.context_data
        self.mock_websocket.receive_json.side_effect = [
            {
                f"{WS_KEYS.ACTION.value}": AI_WS_ACTION_TYPE.SET_CURRENT_MODEL.value,
                "model": "gemini",
            },
            WebSocketDisconnect(),
        ]
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        mock_handle_set.assert_called_once_with(
            context_key=self.context_key,
            data={
                "action": AI_WS_ACTION_TYPE.SET_CURRENT_MODEL.value,
                "model": "gemini",
            },
            redis=self.mock_redis,
        )

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.handle_current_model")
    async def test_websocket_endpoint_current_model(self, mock_handle_current):
        await self.asyncSetUp()
        self.mock_redis.get.return_value = self.context_data
        self.mock_websocket.receive_json.side_effect = [
            {f"{WS_KEYS.ACTION.value}": AI_WS_ACTION_TYPE.CURRENT_MODEL.value},
            WebSocketDisconnect(),
        ]
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        mock_handle_current.assert_called_once_with(
            websocket=self.mock_websocket,
            context_key=self.context_key,
            redis=self.mock_redis,
        )

    @patch("gateways.ai.webSocketManager")
    @patch("gateways.ai.logger")
    async def test_websocket_endpoint_disconnect(self, mock_logger, mock_ws_manager):
        await self.asyncSetUp()
        self.mock_redis.get.return_value = self.context_data
        self.mock_websocket.receive_json.side_effect = WebSocketDisconnect()
        await websocket_endpoint(
            websocket=self.mock_websocket,
            locale=self.locale,
            device_id=self.device_id,
            redis=self.mock_redis,
        )
        mock_ws_manager.disconnect.assert_called_once_with(self.device_id)
        mock_logger.info.assert_called_once_with(
            f"Websocket disconnected: {self.device_id}"
        )


if __name__ == "__main__":
    unittest.main()
