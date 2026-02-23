import time

class CircuitOpenError(Exception):
    pass

class CircuitBreaker:
    def __init__(self, failure_threshold=5, recovery_timeout_s=10):
        self.failure_threshold = failure_threshold
        self.recovery_timeout_s = recovery_timeout_s
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
        self.failures = 0
        self.opened_at = None

    def _to_open(self):
        self.state = "OPEN"
        self.opened_at = time.time()

    def _to_half_open(self):
        self.state = "HALF_OPEN"

    def _to_closed(self):
        self.state = "CLOSED"
        self.failures = 0
        self.opened_at = None

    def call(self, fn):
        if self.state == "OPEN":
            if (time.time() - (self.opened_at or 0)) >= self.recovery_timeout_s:
                self._to_half_open()
            else:
                raise CircuitOpenError("DB circuit is OPEN")

        try:
            result = fn()
            # success path
            if self.state == "HALF_OPEN":
                self._to_closed()
            return result
        except Exception:
            self.failures += 1
            if self.failures >= self.failure_threshold:
                self._to_open()

