from google.oauth2 import service_account
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from constants.googledrive import GOOGLE_PARAMETERS
import os

class GoogleServices:
    def __init__(self):
        self.client_email = GOOGLE_PARAMETERS.GOOGLE_CLIENT_EMAIL
        self.project_id = GOOGLE_PARAMETERS.GOOGLE_PROJECT_ID
        self.service_account_client_id = (
            GOOGLE_PARAMETERS.GOOGLE_SERVICE_ACCOUNT_CLIENT_ID
        )
        self.scopes = ["https://www.googleapis.com/auth/drive"]
        self.credentials = None
        self.drive_service = None

    def authenticate(self):
        if not self.credentials or not self.credentials.valid:
            self.credentials = service_account.Credentials.from_service_account_info(
                {
                    "client_email": self.client_email.value,
                    "private_key": os.getenv("GOOGLE_PRIVATE_KEY_FILE").replace("-/", "\n"),
                    "project_id": self.project_id.value,
                    "service_account_client_id": self.service_account_client_id.value,
                    "token_uri": "https://oauth2.googleapis.com/token",
                },
                scopes=self.scopes,
            )
            if (
                self.credentials
                and self.credentials.expired
            ):
                self.credentials.refresh(Request())
        return self.credentials

    def get_drive_service(self):
        if not self.drive_service:
            self.authenticate()
            self.drive_service = build("drive", "v3", credentials=self.credentials)
        return self.drive_service


googleServices = GoogleServices()
