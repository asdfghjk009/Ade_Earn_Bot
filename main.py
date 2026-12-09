import os
import time
import requests

BOT_TOKEN = os.getenv("BOT_TOKEN")
WID = "YOUR_OWN_PLACEMENT_ID"

TG = f"https://api.telegram.org/bot{BOT_TOKEN}"

def get_ad(user):
    data = {
        "wid": WID,
        "language": user.get("language_code", "en"),
        "isPremium": user.get("is_premium", False),
        "firstName": user.get("first_name", "User"),
        "telegramId": str(user["id"])
    }

    response = requests.post(
        "https://bid.tgads.live/bot-request",
        json=data,
        timeout=15
    )
    response.raise_for_status()
    ads = response.json()
    return ads[0] if ads else None

def send_ad(chat_id, user):
    ad = get_ad(user)

    if not ad:
        requests.post(
            f"{TG}/sendMessage",
            json={"chat_id": chat_id,
                  "text": "এখন কোনো বিজ্ঞাপন পাওয়া যায়নি।"}
        )
        return

    keyboard = {
        "inline_keyboard": [[{
            "text": ad["buttonText"],
            "url": ad["clickUrl"]
        }]]
    }

    requests.post(
        f"{TG}/sendPhoto",
        json={
            "chat_id": chat_id,
            "photo": ad["image"],
            "caption": ad["text"],
            "reply_markup": keyboard
        },
        timeout=20
    ).raise_for_status()

def main():
    offset = None

    while True:
        try:
            result = requests.get(
                f"{TG}/getUpdates",
                params={"offset": offset, "timeout": 30},
                timeout=35
            ).json()

            for update in result.get("result", []):
                offset = update["update_id"] + 1
                message = update.get("message", {})

                if message.get("text") == "/start":
                    send_ad(
                        message["chat"]["id"],
                        message["from"]
                    )

        except Exception as error:
            print("Error:", error)
            time.sleep(5)

if __name__ == "__main__":
    main()
