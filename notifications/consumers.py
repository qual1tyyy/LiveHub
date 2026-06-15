# consumers.py

import json
import asyncio
import websockets

from django.conf import settings
from channels.generic.websocket import AsyncWebsocketConsumer


class LiveScoreConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.match_id = self.scope["url_route"]["kwargs"]["match_id"]

        await self.accept()

        self.pandascore_task = asyncio.create_task(
            self.connect_to_pandascore()
        )

    async def disconnect(self, close_code):
        if hasattr(self, "pandascore_task"):
            self.pandascore_task.cancel()

    async def connect_to_pandascore(self):
        token = settings.PANDASCORE_TOKEN

        url = f"wss://live.pandascore.co/matches/{self.match_id}?token={token}"

        try:
            async with websockets.connect(url) as websocket:
                async for message in websocket:
                    data = json.loads(message)

                    await self.send(text_data=json.dumps({
                        "type": "pandascore_live",
                        "data": data,
                    }))

        except asyncio.CancelledError:
            return

        except Exception as e:
            await self.send(text_data=json.dumps({
                "type": "error",
                "message": str(e),
            }))