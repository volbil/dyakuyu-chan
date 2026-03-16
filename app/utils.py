from datetime import datetime, timedelta, UTC
from functools import lru_cache
from aiogram import Bot
import tomllib


def get_display_name(user_data):
    if not user_data:
        return "Невідомий"

    first_name = user_data.get("first_name", "")
    last_name = user_data.get("last_name", "")
    username = user_data.get("username", "")

    if first_name:
        if last_name:
            return first_name + " " + last_name
        return first_name

    if username:
        return username

    return "Невідомий"


def get_message_content(data):
    """
    Helper function to extract text or media description from a message dict.
    Used for both the main message and the reply quote.
    """
    content = ""

    if data.get("text"):
        content = data["text"]

    caption = data.get("caption") or ""

    # Check for media types if text is empty or to append status
    if data.get("sticker"):
        emoji = data["sticker"].get("emoji", "")
        content = f"[стікер {emoji}]"
    elif data.get("photo"):
        content = "[користувач надіслав фото]"
    elif data.get("video"):
        content = "[користувач надіслав відео]"
    elif data.get("video_note"):
        content = "[користувач надіслав кружочок з відео]"
    elif data.get("voice"):
        content = "[користувач надіслав голосове повідомлення]"
    elif data.get("animation"):
        content = "[користувач надіслав gif]"
    elif data.get("document"):
        content = "[користувач надіслав документ]"

    # If there is a caption, append it
    if caption:
        # If content was a media tag, add caption after it
        if content:
            content = f"{content} {caption}"
        else:
            content = caption

    return content.strip()


def format_message(data):
    try:
        user_name = get_display_name(data.get("from_user"))
        timestamp = data.get("date", 0)

        # 1. Get the content of the current message
        content = get_message_content(data)

        if not content:
            content = "[пусте повідомлення]"

        # Filter out bot commands if needed
        if "/summarize" in content:
            return None

        # 2. Logic for Replies
        reply_info = ""
        reply_data = data.get("reply_to_message")

        if reply_data:
            # Get the name of the person being replied to
            reply_user = get_display_name(reply_data.get("from_user"))

            # Get the text of the message being replied to
            reply_text = get_message_content(reply_data)

            # Truncate reply text if it's too long (to keep logs clean)
            reply_text = reply_text.replace(
                "\n", " "
            )  # Remove newlines in quote
            if len(reply_text) > 30:
                reply_text = reply_text[:30] + "..."

            # Format: Username (replying to OtherUser: "text"): Message
            reply_info = f' (у відповідь на {reply_user}: "{reply_text}")'

        return {
            "timestamp": timestamp,
            "formatted_text": f"{user_name}{reply_info}: {content}",
        }

    except Exception:
        # print(f"Error formatting message: {e}") # Debugging
        return None


def process_logs(log_messages, limit=None):
    messages = []
    total = 0

    # Ensure we are iterating correctly based on your input object structure
    # Assuming log_messages is a list of objects where .data is the dict
    for log in log_messages:
        # Check if log has .data attribute, otherwise use log directly if it's already a dict
        data = log.data if hasattr(log, "data") else log

        result = format_message(data)
        if result:
            messages.append(result)
            total += 1

        if limit and total >= limit:
            break

    # Sort by timestamp
    messages.sort(key=lambda x: x["timestamp"])

    return [m["formatted_text"] for m in messages]


# Replacement for deprecated datetime's utcnow
def utcnow():
    return datetime.now(UTC).replace(tzinfo=None)


@lru_cache()
def get_settings(base_name="default"):
    with open("settings.toml", "rb") as file:
        return tomllib.load(file)[base_name]


@lru_cache()
def get_prompt(filename):
    with open(filename, "r") as file:
        return file.read()


def get_bot():
    settings = get_settings()
    return Bot(token=settings["bot"]["token"])


# Helper function to round a datetime object to the nearest hour/minute/second
def round_datetime(
    date: datetime, hours: int = 1, minutes: int = 60, seconds: int = 60
):
    return date - timedelta(
        hours=date.hour % hours,
        minutes=date.minute % minutes,
        seconds=date.second % seconds,
        microseconds=date.microsecond,
    )
