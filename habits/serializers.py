from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import MAX_PERIODICITY, MAX_TIME_TO_RUN, Habit

User = get_user_model()


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = [
            "id", "owner", "place", "time", "action", "is_pleasant",
            "related_habit", "periodicity", "reward", "time_to_run", "is_public",
        ]
        read_only_fields = ["owner"]

    def validate(self, attrs):
        def val(field, default=None):
            if field in attrs:
                return attrs[field]
            if self.instance is not None:
                return getattr(self.instance, field)
            return default

        reward = val("reward", "")
        related = val("related_habit")
        pleasant = val("is_pleasant", False)
        time_to_run = val("time_to_run", MAX_TIME_TO_RUN)
        periodicity = val("periodicity", 1)
        errors = {}
        if reward and related:
            errors["reward"] = "Нельзя указывать вознаграждение и связанную привычку одновременно."
        if time_to_run and time_to_run > MAX_TIME_TO_RUN:
            errors["time_to_run"] = "Время выполнения не должно превышать 120 секунд."
        if not 1 <= periodicity <= MAX_PERIODICITY:
            errors["periodicity"] = "Привычку нужно выполнять не реже одного раза в 7 дней."
        if related and not related.is_pleasant:
            errors["related_habit"] = "Связанной может быть только приятная привычка."
        if pleasant and (reward or related):
            errors["is_pleasant"] = (
                "У приятной привычки не может быть вознаграждения "
                "или связанной привычки."
            )
        if errors:
            raise serializers.ValidationError(errors)
        return attrs


class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
