import json
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass

import allure
import httpx
from confluent_kafka import Message


@dataclass
class _HTTPPoll:
    attempts: int = 0
    last: httpx.Response | None = None


_http_poll: ContextVar[_HTTPPoll | None] = ContextVar("http_poll", default=None)


@contextmanager
def summarize_http_poll() -> Iterator[None]:
    """Report only the last exchange, including on timeout or a failed contract check."""
    poll = _HTTPPoll()
    token = _http_poll.set(poll)
    try:
        yield
    finally:
        _http_poll.reset(token)
        allure.attach(str(poll.attempts), name="HTTP attempts", attachment_type=allure.attachment_type.TEXT)
        if poll.last is not None:
            _attach_http(poll.last)


def report_http(response: httpx.Response) -> None:
    poll = _http_poll.get()
    if poll is None:
        _attach_http(response)
        return
    poll.attempts += 1
    poll.last = response


def _attach_http(response: httpx.Response) -> None:
    request = response.request
    name = f"{request.method} {request.url.path}"
    allure.attach(
        f"{request.method} {request.url}\n{request.content.decode(errors='replace')}",
        name=f"Request: {name}",
        attachment_type=allure.attachment_type.TEXT,
    )
    allure.attach(
        response.text,
        name=f"Response: {response.status_code} {name}",
        attachment_type=allure.attachment_type.JSON,
    )


def attach_message(message: Message, direction: str) -> None:
    metadata = {
        "topic": message.topic(),
        "partition": message.partition(),
        "offset": message.offset(),
        "key": (message.key() or b"").decode(errors="replace"),
    }
    allure.attach(
        json.dumps(metadata, indent=2),
        name=f"{direction} {message.topic()} metadata",
        attachment_type=allure.attachment_type.JSON,
    )
    allure.attach(
        message.value() or b"",
        name=f"{direction} {message.topic()} payload",
        attachment_type=allure.attachment_type.JSON,
    )
