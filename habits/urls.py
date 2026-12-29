from django.urls import path

from .views import (
    HabitDetailView,
    HabitListCreateView,
    HabitPublicListView,
    LoginView,
    RegisterView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("habits/", HabitListCreateView.as_view(), name="habit-list"),
    path("habits/public/", HabitPublicListView.as_view(), name="habit-public"),
    path("habits/<int:pk>/", HabitDetailView.as_view(), name="habit-detail"),
]
