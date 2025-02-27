import unittest

from utils.logger import logger


class TestLogger(unittest.TestCase):

    def test_logger_configuration(self):
        self.assertEqual(logger.name, "     ")
        self.assertIsNotNone(logger)


if __name__ == "__main__":
    unittest.main()
