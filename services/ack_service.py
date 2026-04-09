import httpx
from config.settings import API_BASE_URL
from utils.logger import logger

async def send_ack(order_id):
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{API_BASE_URL}/api/priox/order/polling-ack",
                json={"orderId": order_id}
            )

        if response.status_code == 200:
            logger.info(f"ACK success for {order_id}")
        else:
            logger.error(f"ACK failed: {response.status_code}")
    except Exception as e:
        logger.error(f"Failed to send ACK: {e}")