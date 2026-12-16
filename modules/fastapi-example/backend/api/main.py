import socket
import os
import time
import asyncio

from contextlib import asynccontextmanager
from typing import Union

import aiohttp  # type: ignore[import-not-found]

from fastapi import FastAPI, APIRouter, Request  # type: ignore[import-not-found]

from api import eight_ball


@asynccontextmanager
async def lifespan(api: FastAPI):

    connector = aiohttp.TCPConnector(
        limit=100,
        limit_per_host=100,
        keepalive_timeout=30,
    )

    timeout = aiohttp.ClientTimeout(total=10)

    api.state.http = aiohttp.ClientSession(
        connector=connector,
        timeout=timeout,
    )

    api.state.request_semaphore = asyncio.Semaphore(100)

    yield

    await api.state.http.close()


api = FastAPI(lifespan=lifespan)
router = APIRouter()


@api.get("/")
def read_root():
    return {"Hello": "World"}


@api.get("/alive")
def keep_alive():
    return "I'm alive!"


@api.get("/health")
def health():
    return {
        "git_hash": os.environ["GIT_HASH"],
        "hostname": os.uname().nodename,
        "ip_address": socket.gethostbyname(socket.gethostname()),
        "server_time": int(time.time()),
    }


@api.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}


@api.get("/google")
async def google(request: Request):

    wait_start = time.perf_counter()

    async with request.app.state.request_semaphore:
        semaphore_wait = time.perf_counter() - wait_start

        google_start = time.perf_counter()

        async with request.app.state.http.get("https://www.google.com") as response:
            body = (await response.text())[:500]
            google_time = time.perf_counter() - google_start

            return {
                "status_code": response.status,
                "url": str(response.url),
                "response": body,
                "semaphore_wait_ms": round(semaphore_wait * 1000, 2),
                "google_time_ms": round(google_time * 1000, 2),
            }


router.include_router(
    eight_ball.router,
    prefix="/8ball",
    tags=["eight_ball"],
)

api.include_router(router)
