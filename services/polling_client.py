import asyncio
import httpx
from typing import Any, Dict, List

from config.settings import API_BASE_URL, POLL_INTERVAL
from utils.logger import logger
from services.order_processor import process_order

# 🔥 Configurable constants (can move to settings.py later)
REQUEST_TIMEOUT = 10.0  # seconds


async def poll_orders():
    """
    Polls backend for pending orders.
    This acts as a fallback mechanism when WebSocket fails.
    Runs continuously in background.
    """

    while True:
        try:
            async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:

                response = await client.get(
                    f"{API_BASE_URL}/api/priox/order/get-pending-orders"
                )

                # ✅ 1. HTTP STATUS CHECK
                if response.status_code != 200:
                    logger.warning(f"[Polling] Failed: HTTP {response.status_code}")
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                # ✅ 2. SAFE JSON PARSE
                try:
                    data: Dict[str, Any] = response.json()
                except Exception as e:
                    logger.error(f"[Polling] Invalid JSON response: {e}")
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                # ✅ 3. ROOT VALIDATION
                if not isinstance(data, dict):
                    logger.warning("[Polling] Invalid response format: expected dict")
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                orders: List[Dict[str, Any]] = data.get(
                    "listOfOrdersDataWithPaymentSuccess"
                )

                # ✅ 4. LIST VALIDATION
                if not isinstance(orders, list):
                    logger.warning("[Polling] Invalid orders list structure")
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                if not orders:
                    logger.debug("[Polling] No pending orders")
                    await asyncio.sleep(POLL_INTERVAL)
                    continue

                # ✅ 5. PROCESS EACH ORDER SAFELY
                for order in orders:

                    if not isinstance(order, dict):
                        logger.warning("[Polling] Skipping invalid order format")
                        continue

                    order_id = order.get("orderId")
                    documents = order.get("documentList")

                    # 🔥 EXTRA HARDENING
                    if not order_id:
                        logger.warning("[Polling] Missing orderId, skipping")
                        continue

                    if not isinstance(documents, list):
                        logger.warning(f"[Polling] Invalid document list for {order_id}")
                        continue

                    try:
                        logger.info(f"[Polling] Processing order: {order_id}")
                        await process_order(order)

                    except Exception as e:
                        logger.error(f"[Polling] Order processing failed ({order_id}): {e}")

        except httpx.ConnectError:
            logger.error("[Polling] Connection failed (backend down?)")

        except httpx.ReadTimeout:
            logger.error("[Polling] Request timeout")

        except Exception as e:
            logger.error(f"[Polling] Unexpected error: {e}")

        # 🔁 Wait before next poll
        await asyncio.sleep(POLL_INTERVAL)