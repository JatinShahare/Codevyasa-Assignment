import random
import time

class RetryableDBError(Exception):
    pass

def retry_with_backoff(fn, *, max_attempts=5, base_delay=0.1, max_delay=2.0):
    """
    Exponential backoff with full jitter.
    base_delay seconds -> grows exponentially, capped at max_delay.
    """
    attempt = 0
    while True:
        try:
            return fn()
        except RetryableDBError:
            attempt += 1
            if attempt >= max_attempts:
                raise
            sleep = min(max_delay, base_delay * (2 ** (attempt - 1)))
            sleep = random.uniform(0, sleep)  # jitter
            time.sleep(sleep)
