import asyncio
import json
import websockets
from datetime import datetime

from config.settings import WEBSOCKET_URL, RECONNECT_DELAY
from utils.logger import logger
from services.order_processor import process_order

last_pong_time = datetime.utcnow()

async def handle_message(ws, message):
    data = json.loads(message)
    msg_type = data.get("type")

    if msg_type == "NEW_ORDER":
        order = data.get("data")
        order_id = order.get("orderId")

        await process_order(order)

        # 🔥 SEND ACK VIA WEBSOCKET (IMPORTANT)
        await ws.send(json.dumps({
            "type": "ACK",
            "orderId": order_id
        }))

    elif msg_type == "PING":
        await ws.send(json.dumps({"type": "PONG"}))


async def connect_websocket():
    global last_pong_time

    while True:
        try:
            logger.info("Connecting to WebSocket...")

            async with websockets.connect(WEBSOCKET_URL) as ws:
                logger.info("WebSocket connected")

                last_pong_time = datetime.utcnow()

                while True:
                    message = await ws.recv()
                    await handle_message(ws, message)

        except Exception as e:
            logger.error(f"WebSocket error: {e}")
            logger.info(f"Reconnecting in {RECONNECT_DELAY}s...")
            await asyncio.sleep(RECONNECT_DELAY)