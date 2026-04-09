import asyncio
from utils.logger import logger
from services.ack_service import send_ack
from services.idempotency_store import load_processed_orders, save_processed_orders

processed_orders = load_processed_orders()

async def process_order(order):
    try:
        order_id = order.get("orderId")

        # 🔥 IDEMPOTENCY CHECK
        if order_id in processed_orders:
            logger.info(f"Skipping duplicate order: {order_id}")
            return

        logger.info(f"Processing order: {order_id}")

        await asyncio.sleep(2)  # simulate work

        # Mark as processed
        processed_orders.add(order_id)
        save_processed_orders(processed_orders)

        # HTTP ACK (fallback)
        await send_ack(order_id)

    except Exception as e:
        logger.error(f"Order processing failed: {e}")