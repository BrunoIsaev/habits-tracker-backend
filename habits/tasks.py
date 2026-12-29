import os

import requests
from celery import shared_task
from django.utils import timezone

from .models import Habit


def send_telegram(text):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
    if not token or not chat_id:
        return False
    url = "https://api.telegram.org/bot%s/sendMessage" % token
    response = requests.post(url, json={"chat_id": chat_id, "text": text}, timeout=10)
    return response.status_code == 200


@shared_task
def send_reminders():
    now = timezone.localtime()
    habits = Habit.objects.filter(
        is_pleasant=False,
        time__hour=now.hour,
        time__minute=now.minute,
    )
    sent = 0
    for habit in habits:
        if habit.last_reminded and (now.date() - habit.last_reminded).days < habit.periodicity:
            continue
        text = "Напоминание: %s в %s в %s" % (
            habit.action, habit.place, habit.time.strftime("%H:%M")
        )
        if send_telegram(text):
            habit.last_reminded = now.date()
            habit.save(update_fields=["last_reminded"])
            sent += 1
    return sent
