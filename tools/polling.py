from collections.abc import Callable
from time import monotonic, sleep

from config import settings


def poll_while[T](
    read: Callable[[float], T],
    pending: Callable[[T], bool],
    *,
    description: str,
) -> T:
    """Repeat only pending reads. Give each attempt at most the remaining time."""
    deadline = monotonic() + settings.wait_timeout_seconds
    attempts = 0
    result: T | None = None
    while (remaining := deadline - monotonic()) > 0:
        result = read(min(remaining, settings.request_timeout_seconds))
        attempts += 1
        if not pending(result):
            return result

        sleep(min(settings.poll_interval_seconds, max(0, deadline - monotonic())))

    raise TimeoutError(
        f"Timed out after {settings.wait_timeout_seconds:g}s waiting for {description}. "
        f"Reads: {attempts}. Last result: {result!r}"
    )
