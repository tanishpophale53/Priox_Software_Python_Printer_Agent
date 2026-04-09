import asyncio
from services.websocket_client import connect_websocket
from services.polling_client import poll_orders
from utils.logger import logger

async def main():
    logger.info("Starting Vendor Agent...")

    await asyncio.gather(
        connect_websocket(),  # real-time
        poll_orders()         # fallback
    )

if __name__ == "__main__":
    asyncio.run(main())