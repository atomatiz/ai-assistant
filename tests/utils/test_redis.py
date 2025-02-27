import unittest
from unittest.mock import MagicMock, patch

from constants.redis import REDIS_CONNECTION_PARAMETERS
from utils.redis import RedisManager, redisManager


class TestRedisManager(unittest.TestCase):

    @patch("utils.redis.Redis")
    def test_init(self, mock_redis):
        RedisManager()
        mock_redis.assert_called_once_with(
            host=REDIS_CONNECTION_PARAMETERS.HOST.value,
            port=REDIS_CONNECTION_PARAMETERS.PORT.value,
            username=REDIS_CONNECTION_PARAMETERS.USERNAME.value,
            password=REDIS_CONNECTION_PARAMETERS.PASSWORD.value,
            decode_responses=REDIS_CONNECTION_PARAMETERS.DECODE_RESPONSE.value,
        )

    def test_check_redis_connection(self):
        redis_manager = RedisManager()
        self.assertTrue(hasattr(redis_manager, "check_redis_connection"))
        self.assertTrue(callable(redis_manager.check_redis_connection))

    def test_get_redis(self):
        redis_manager = RedisManager()
        mock_redis = MagicMock()
        redis_manager.redis = mock_redis
        result = redis_manager.get_redis()
        self.assertEqual(result, mock_redis)

    def test_singleton_instance(self):
        self.assertIsInstance(redisManager, RedisManager)


if __name__ == "__main__":
    unittest.main()
