import requests

from app.config import (
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID
)


class TelegramService:

    def __init__(self):
        self.token = TELEGRAM_BOT_TOKEN
        self.chat_id = TELEGRAM_CHAT_ID

    def send_photo_path(self, image_path, caption):
        if not self.token or not self.chat_id:
            print("Telegram is not configured")
            return False

        url = (
            f"https://api.telegram.org/"
            f"bot{self.token}/sendPhoto"
        )

        try:
            with open(image_path, "rb") as image:
                response = requests.post(
                    url,
                    data={
                        "chat_id": self.chat_id,
                        "caption": caption
                    },
                    files={
                        "photo": (
                            "incident.jpg",
                            image,
                            "image/jpeg"
                        )
                    },
                    timeout=15
                )

            response.raise_for_status()

            payload = response.json()

            if not payload.get("ok"):
                print("Telegram rejected the notification")
                return False

            print("Telegram notification sent")
            return True

        except (requests.RequestException, ValueError, OSError) as error:
            print(f"Telegram notification failed: {error}")
            return False