import unittest
from unittest.mock import MagicMock, patch

from constants.i18n import DOMAIN, LOCALEDIR
from utils.i18n import t


class TestI18n(unittest.TestCase):

    @patch("utils.i18n.gettext.translation")
    def test_t_function(self, mock_translation):
        mock_i18n = MagicMock()
        mock_gettext = MagicMock(return_value="Translated Text")
        mock_i18n.gettext = mock_gettext
        mock_translation.return_value = mock_i18n
        result = t("en", "test_key")
        mock_translation.assert_called_once_with(
            domain=DOMAIN, localedir=LOCALEDIR, fallback=True, languages=["en"]
        )
        mock_gettext.assert_called_once_with("test_key")
        self.assertEqual(result, "Translated Text")


if __name__ == "__main__":
    unittest.main()
