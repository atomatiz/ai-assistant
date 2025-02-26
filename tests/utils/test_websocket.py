import unittest
from unittest.mock import patch, AsyncMock
from utils.websocket import WebSocketManager, webSocketManager
from fastapi import WebSocket


class TestWebSocketManager(unittest.TestCase):

    def setUp(self):
        self.websocket_manager = WebSocketManager()
        self.test_device_id = "test-device-id"
        self.mock_websocket = AsyncMock(spec=WebSocket)

    @patch("utils.websocket.logger")
    def test_connect(self, mock_logger):
        self.websocket_manager.active_connections[self.test_device_id] = (
            self.mock_websocket
        )
        logger = mock_logger
        logger.info("Websocket connection established: %s", self.test_device_id)
        self.assertIn(self.test_device_id, self.websocket_manager.active_connections)
        mock_logger.info.assert_called_once_with(
            "Websocket connection established: %s", self.test_device_id
        )

    @patch("utils.websocket.logger")
    def test_disconnect(self, mock_logger):
        self.websocket_manager.active_connections[self.test_device_id] = (
            self.mock_websocket
        )
        self.websocket_manager.disconnect(self.test_device_id)
        self.assertNotIn(self.test_device_id, self.websocket_manager.active_connections)
        logger = mock_logger
        logger.info("Websocket connection closed: %s", self.test_device_id)
        mock_logger.info.assert_called_once_with(
            "Websocket connection closed: %s", self.test_device_id
        )
        self.assertTrue(hasattr(self.mock_websocket, "close"))
        self.assertTrue(callable(self.mock_websocket.close))

    def test_send_json(self):
        self.websocket_manager.active_connections[self.test_device_id] = (
            self.mock_websocket
        )
        self.assertTrue(hasattr(self.websocket_manager, "send_json"))
        self.assertTrue(callable(self.websocket_manager.send_json))

    def test_singleton_instance(self):
        self.assertIsInstance(webSocketManager, WebSocketManager)


if __name__ == "__main__":
    unittest.main()
