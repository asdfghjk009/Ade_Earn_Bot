import os
import time
import requests

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADEXIUM_WID = os.environ["ADEXIUM_WID"]

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"
ADEXIUM_API = "https://bid.tgads.live/bot-request"

def telegram(method, data):
    response = requests.post(
        f"{TELEGRAM_API}/{method}",
        data=data,
        timeout=40
    )
    response.raise_for_status()
    return response.json()

def send_ad(user):
    payload = {
        "wid": ADEXIUM_WID,
        "language": user.get("language_code") or "en",
        "isPremium": user.get("is_premium", False),
        "firstName": user.get("first_name", "User"),
        "telegramId": str(user["id"])
    }

    response = requests.post(
        ADEXIUM_API,
        json=payload,
        timeout=30
    )
    response.raise_for_status()

    ads = response.json()

    if not ads:
        return False

    ad = ads[0]

    keyboard = {
        "inline_keyboard": [[{
            "text": ad["buttonText"],
            "url": ad["clickUrl"]
        }]]
    }

    telegram("sendPhoto", {
        "chat_id": user["id"],
        "photo": ad["image"],
        "caption": ad["text"],
        "reply_markup": __import__("json").dumps(keyboard)
    })

    return True

def main():
    offset = None

    while True:
        try:
            params = {"timeout": 30}
            if offset is not None:
                params["offset"] = offset

            result = requests.get(
                f"{TELEGRAM_API}/getUpdates",
                params=params,
                timeout=40
            ).json()

            for update in result.get("result", []):
                offset = update["update_id"] + 1

                message = update.get("message", {})
                user = message.get("from", {})
                chat_id = message.get("chat", {}).get("id")
                command = message.get("text", "").split()[0] if message.get("text") else ""

                if command == "/start":
                    telegram("sendMessage", {
                        "chat_id": chat_id,
                        "text": "Welcome! Send /ad to receive an advertisement."
                    })

                elif command == "/ad" and user:
                    try:
                        sent = send_ad(user)
                        if not sent:
                            telegram("sendMessage", {
                                "chat_id": chat_id,
                                "text": "No advertisement available right now."
                            })
                    except Exception:
                        telegram("sendMessage", {
                            "chat_id": chat_id,
                            "text": "Sorry, ad service is temporarily unavailable."
                        })

        except Exception as error:
            print("Bot error:", error)
            time.sleep(5)

if __name__ == "__main__":
    main()
