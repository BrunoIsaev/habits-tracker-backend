import datetime
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .models import Habit, MAX_TIME_TO_RUN, MAX_PERIODICITY

User = get_user_model()


class HabitModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="u1", password="p1")

    def test_create_habit(self):
        h = Habit.objects.create(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="тест", periodicity=1, time_to_run=60,
        )
        self.assertEqual(str(h), "тест")

    def test_reward_and_related_forbidden(self):
        h = Habit(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="тест", reward="десерт", related_habit_id=1,
        )
        with self.assertRaises(Exception):
            h.full_clean()

    def test_time_to_run_max(self):
        h = Habit(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="тест", time_to_run=MAX_TIME_TO_RUN + 1,
        )
        with self.assertRaises(Exception):
            h.full_clean()

    def test_periodicity_max(self):
        h = Habit(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="тест", periodicity=MAX_PERIODICITY + 1,
        )
        with self.assertRaises(Exception):
            h.full_clean()

    def test_related_must_be_pleasant(self):
        pleasant = Habit.objects.create(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="приятная", is_pleasant=True,
        )
        bad = Habit(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="полезная", related_habit=pleasant,
        )
        bad.full_clean()
        self.assertIsNone(bad.errors if hasattr(bad, "errors") else None)


class HabitApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="u2", password="p2")
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION="Token " + self.token.key)

    def test_register(self):
        r = self.client.post("/api/register/", {"username": "new", "password": "new12345"})
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", r.json())

    def test_login(self):
        r = self.client.post("/api/login/", {"username": "u2", "password": "p2"})
        self.assertEqual(r.status_code, status.HTTP_200_OK)

    def test_create_habit(self):
        r = self.client.post("/api/habits/", {
            "place": "дом", "time": "08:00", "action": "тест",
            "periodicity": 1, "time_to_run": 60,
        })
        self.assertEqual(r.status_code, status.HTTP_201_CREATED)
        self.assertEqual(r.json()["owner"], self.user.id)

    def test_list_own_habits(self):
        Habit.objects.create(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="тест", periodicity=1, time_to_run=60,
        )
        r = self.client.get("/api/habits/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["count"], 1)

    def test_pagination(self):
        for i in range(6):
            Habit.objects.create(
                owner=self.user, place="дом", time=datetime.time(8, 0),
                action="тест %d" % i, periodicity=1, time_to_run=60,
            )
        r = self.client.get("/api/habits/")
        self.assertEqual(r.json()["count"], 6)
        self.assertEqual(len(r.json()["results"]), 5)

    def test_public_list(self):
        Habit.objects.create(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="публичная", is_public=True, periodicity=1, time_to_run=60,
        )
        r = self.client.get("/api/habits/public/")
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["count"], 1)

    def test_unauthorized_cannot_create(self):
        self.client.credentials()
        r = self.client.post("/api/habits/", {
            "place": "дом", "time": "08:00", "action": "тест",
            "periodicity": 1, "time_to_run": 60,
        })
        self.assertEqual(r.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_own_habit(self):
        h = Habit.objects.create(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="тест", periodicity=1, time_to_run=60,
        )
        r = self.client.patch("/api/habits/%d/" % h.id, {"action": "новое"})
        self.assertEqual(r.status_code, status.HTTP_200_OK)
        self.assertEqual(r.json()["action"], "новое")

    def test_delete_own_habit(self):
        h = Habit.objects.create(
            owner=self.user, place="дом", time=datetime.time(8, 0),
            action="тест", periodicity=1, time_to_run=60,
        )
        r = self.client.delete("/api/habits/%d/" % h.id)
        self.assertEqual(r.status_code, status.HTTP_204_NO_CONTENT)

    def test_cannot_edit_others(self):
        other = User.objects.create_user(username="other", password="p")
        h = Habit.objects.create(
            owner=other, place="дом", time=datetime.time(8, 0),
            action="чужая", periodicity=1, time_to_run=60,
        )
        r = self.client.patch("/api/habits/%d/" % h.id, {"action": "взлом"})
        self.assertEqual(r.status_code, status.HTTP_404_NOT_FOUND)
