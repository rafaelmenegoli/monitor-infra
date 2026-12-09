import asyncio

import httpx

from src.agent.metrics import collect

API_URL = "http://localhost:8000/metrics"
INTERVAL_SECONDS = 5


async def main():
    async with httpx.AsyncClient(timeout=5) as client:
        while True:
            metric = await asyncio.to_thread(collect)
            try:
                resp = await client.post(API_URL, json=metric)
                print(f"enviado: cpu={metric['cpu_percent']}% status={resp.status_code}")
            except httpx.HTTPError as exc:
                print(f"falha ao enviar: {exc}")
            await asyncio.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    asyncio.run(main())