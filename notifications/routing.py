# routing.py

from django.urls import re_path
from .consumers import LiveScoreConsumer

websocket_urlpatterns = [
    re_path(r"ws/live-score/(?P<match_id>\d+)/$", LiveScoreConsumer.as_asgi()),
]