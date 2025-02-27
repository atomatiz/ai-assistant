import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# flake8: noqa: E402 - Module level imports not at top of file
from tests.gateways.test_ai import TestAIGateway
from tests.services.test_ai import TestAIService
from tests.services.test_file import TestFileService
from tests.utils.test_google import TestGoogleServices
from tests.utils.test_i18n import TestI18n
from tests.utils.test_logger import TestLogger
from tests.utils.test_redis import TestRedisManager
from tests.utils.test_websocket import TestWebSocketManager

if __name__ == "__main__":
    loader = unittest.TestLoader()
    test_suite = unittest.TestSuite()

    test_suite.addTests(loader.loadTestsFromTestCase(TestFileService))
    test_suite.addTests(loader.loadTestsFromTestCase(TestAIService))
    test_suite.addTests(loader.loadTestsFromTestCase(TestAIGateway))
    test_suite.addTests(loader.loadTestsFromTestCase(TestGoogleServices))
    test_suite.addTests(loader.loadTestsFromTestCase(TestI18n))
    test_suite.addTests(loader.loadTestsFromTestCase(TestLogger))
    test_suite.addTests(loader.loadTestsFromTestCase(TestRedisManager))
    test_suite.addTests(loader.loadTestsFromTestCase(TestWebSocketManager))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)

    sys.exit(not result.wasSuccessful())
