from enum import Enum

from core.setting import settings


class GOOGLE_PARAMETERS(str, Enum):
    GOOGLE_CLIENT_EMAIL = settings.GOOGLE_CLIENT_EMAIL
    GOOGLE_SERVICE_ACCOUNT_CLIENT_ID = settings.GOOGLE_SERVICE_ACCOUNT_CLIENT_ID
    GOOGLE_PROJECT_ID = settings.GOOGLE_PROJECT_ID
