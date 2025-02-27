import unittest
from unittest.mock import MagicMock, patch

from utils.google import GoogleServices


class TestGoogleServices(unittest.TestCase):

    def setUp(self):
        self.google_services = GoogleServices()

    @patch("utils.google.service_account.Credentials.from_service_account_info")
    @patch("os.getenv")
    def test_authenticate(self, mock_getenv, mock_credentials):
        mock_creds = MagicMock()
        mock_credentials.return_value = mock_creds
        mock_getenv.return_value = "private-key-content"
        result = self.google_services.authenticate()
        mock_credentials.assert_called_once()
        self.assertEqual(result, mock_creds)

    @patch("utils.google.GoogleServices.authenticate")
    @patch("utils.google.build")
    def test_get_drive_service(self, mock_build, mock_authenticate):
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        result = self.google_services.get_drive_service()
        mock_authenticate.assert_called_once()
        mock_build.assert_called_once_with(
            "drive", "v3", credentials=self.google_services.credentials
        )
        self.assertEqual(result, mock_service)
        self.google_services.drive_service = mock_service
        result = self.google_services.get_drive_service()
        self.assertEqual(mock_authenticate.call_count, 1)
        self.assertEqual(result, mock_service)


if __name__ == "__main__":
    unittest.main()
