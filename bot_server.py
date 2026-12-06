
import os
import requests
from flask import Flask, request, jsonify
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

app = Flask(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
GITHUB_TOKEN = os.environ["CHAKRI_GITHUB_TOKEN"]

OWNER = "kashifasr0-bit"
REPO = "number-chakri"
WORKFLOW = "chakri.yml"
USER_ID = 8775652777

TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"
GITHUB_API = (
    f"https://api.github.com/repos/{OWNER}/{REPO}"
    f"/actions/workflows/{WORKFLOW}/dispatches"
)


def telegram(method, data):
    response = requests.post(
        f"{TELEGRAM_API}/{method}",
        json=data,
        timeout=20
    )
    response.raise_for_status()
    return response.json()


def send_button(chat_id):
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🎡 CHAKRI CHALAO",
            callback_data="run_chakri"
        )]
    ])

    telegram("sendMessage", {
        "chat_id": chat_id,
        "text": "🎡 NUMBER CHAKRI\n\nChakri chalane ke liye button dabayein:",
        "reply_markup": keyboard.to_dict()
    })


@app.route("/", methods=["GET"])
def home():
    return "NUMBER CHAKRI BOT IS RUNNING", 200


@app.route("/telegram-webhook", methods=["POST"])
def webhook():
    update = request.get_json(silent=True) or {}

    if "message" in update:
        message = update["message"]
        user = message.get("from", {})
        chat_id = message.get("chat", {}).get("id")

        if user.get("id") == USER_ID and chat_id:
            if message.get("text", "").startswith("/start"):
                send_button(chat_id)

        return jsonify({"ok": True})

    if "callback_query" in update:
        query = update["callback_query"]
        user = query.get("from", {})
        query_id = query.get("id")

        if user.get("id") != USER_ID:
            telegram("answerCallbackQuery", {
                "callback_query_id": query_id,
                "text": "Aapko permission nahi hai.",
                "show_alert": True
            })
            return jsonify({"ok": True})

        if query.get("data") == "run_chakri":
            telegram("answerCallbackQuery", {
                "callback_query_id": query_id,
                "text": "Chakri shuru ho rahi hai!"
            })

            response = requests.post(
                GITHUB_API,
                headers={
                    "Authorization": f"Bearer {GITHUB_TOKEN}",
                    "Accept": "application/vnd.github+json",
                    "X-GitHub-Api-Version": "2022-11-28"
                },
                json={"ref": "main"},
                timeout=20
            )

            if response.status_code == 204:
                chat_id = query["message"]["chat"]["id"]
                telegram("sendMessage", {
                    "chat_id": chat_id,
                    "text": "✅ Aapki Chakri GitHub par chala di gayi hai!"
                })
            else:
                raise RuntimeError(
                    f"GitHub error: {response.status_code} {response.text}"
                )

        return jsonify({"ok": True})

    return jsonify({"ok": True})


def setup_webhook():
    base_url = os.environ.get("RENDER_EXTERNAL_URL")

    if not base_url:
        print("RENDER_EXTERNAL_URL not available yet")
        return

    result = telegram("setWebhook", {
        "url": base_url.rstrip("/") + "/telegram-webhook"
    })

    print("Telegram webhook setup:", result)


if __name__ == "__main__":
    setup_webhook()
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
