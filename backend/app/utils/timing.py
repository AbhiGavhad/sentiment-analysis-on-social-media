"""Timing utilities for performance measurement."""

import time
from contextlib import contextmanager


@contextmanager
def timer():
    """Context manager that yields elapsed time in milliseconds."""
    start = time.perf_counter()
    yield lambda: (time.perf_counter() - start) * 1000
