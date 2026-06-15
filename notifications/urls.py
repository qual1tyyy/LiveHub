from django.urls import path
from . import views

app_name = 'notifications'


urlpatterns = [
    path("matches/", views.matches_api, name="matches_api"),
    path("matches-page/", views.matches_page, name="matches_page"),
    path("live/", views.live, name="live"),
    path("api/live-matches/", views.live_matches, name="live_matches"),
]