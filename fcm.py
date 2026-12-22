import json

import requests
from google.auth.transport.requests import Request
from google.oauth2 import service_account

from config import Config

FCM_SCOPE = "https://www.googleapis.com/auth/firebase.messaging"
CHANNEL_ID = "high_importance_channel"

_credentials = None


def _get_credentials():
    global _credentials
    if _credentials is None:
        if not Config.SERVICE_ACCOUNT_FILE.exists():
            raise RuntimeError(
                "File service-account.json tidak ditemukan. Taruh di folder notification_api/ "
                "atau notification_sender/, atau isi SERVICE_ACCOUNT_FILE di .env"
            )
        _credentials = service_account.Credentials.from_service_account_file(
            str(Config.SERVICE_ACCOUNT_FILE), scopes=[FCM_SCOPE]
        )
    return _credentials


def get_project_id() -> str:
    return _get_credentials().project_id


def _get_access_token() -> str:
    creds = _get_credentials()
    if not creds.valid:
        creds.refresh(Request())
    return creds.token


def build_message(target_key: str, target_value: str, title: str, body: str,
                  image: str | None = None, data: dict | None = None,
                  tag: str | None = None) -> dict:
    message = {
        target_key: target_value,
        "notification": {"title": title, "body": body},
        "android": {"priority": "high", "notification": {"channel_id": CHANNEL_ID}},
    }
    if image:
        message["notification"]["image"] = image
    if data:
        message["data"] = {str(k): str(v) for k, v in data.items()}
    if tag:
        message["android"]["notification"]["tag"] = tag
    return message


def build_data_message(token: str, data: dict) -> dict:
    return {
        "token": token,
        "data": {str(k): str(v) for k, v in data.items()},
        "android": {"priority": "high"},
    }


def send(message: dict) -> tuple[int, dict]:
    resp = requests.post(
        f"https://fcm.googleapis.com/v1/projects/{get_project_id()}/messages:send",
        headers={
            "Authorization": f"Bearer {_get_access_token()}",
            "Content-Type": "application/json; charset=utf-8",
        },
        data=json.dumps({"message": message}),
        timeout=30,
    )
    try:
        body = resp.json()
    except ValueError:
        body = {"raw": resp.text}
    return resp.status_code, body


def is_token_dead(status: int, body: dict) -> bool:
    if status == 404:
        return True
    text = json.dumps(body)
    return "UNREGISTERED" in text or "not a valid FCM registration token" in text