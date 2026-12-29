from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

MAX_TIME_TO_RUN = 120
MAX_PERIODICITY = 7


class Habit(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="владелец",
    )
    place = models.CharField(max_length=100, verbose_name="место")
    time = models.TimeField(verbose_name="время")
    action = models.CharField(max_length=255, verbose_name="действие")
    is_pleasant = models.BooleanField(default=False, verbose_name="приятная привычка")
    related_habit = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="related_from",
        verbose_name="связанная привычка",
    )
    periodicity = models.PositiveIntegerField(default=1, verbose_name="периодичность в днях")
    reward = models.CharField(max_length=255, blank=True, default="", verbose_name="вознаграждение")
    time_to_run = models.PositiveIntegerField(
        default=MAX_TIME_TO_RUN,
        verbose_name="время выполнения в секундах",
    )
    is_public = models.BooleanField(default=False, verbose_name="публичная")
    last_reminded = models.DateField(null=True, blank=True, verbose_name="последнее напоминание")

    class Meta:
        verbose_name = "привычка"
        verbose_name_plural = "привычки"

    def __str__(self):
        return self.action

    def clean(self):
        errors = {}
        if self.reward and self.related_habit:
            errors["reward"] = "Нельзя указывать вознаграждение и связанную привычку одновременно."
        if self.time_to_run > MAX_TIME_TO_RUN:
            errors["time_to_run"] = "Время выполнения не должно превышать 120 секунд."
        if self.periodicity < 1 or self.periodicity > MAX_PERIODICITY:
            errors["periodicity"] = "Привычку нужно выполнять не реже одного раза в 7 дней."
        if self.related_habit and not self.related_habit.is_pleasant:
            errors["related_habit"] = "Связанной может быть только приятная привычка."
        if self.is_pleasant and (self.reward or self.related_habit):
            errors["is_pleasant"] = (
                "У приятной привычки не может быть вознаграждения "
                "или связанной привычки."
            )
        if errors:
            raise ValidationError(errors)
