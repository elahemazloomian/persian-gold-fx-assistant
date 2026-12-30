"""Small in-memory cache with a time limit. It lives only as long as the service runs."""
import threading
import time


class TTLCache:
    def __init__(self, clock=time.monotonic):
        self.clock, self.items, self.lock = clock, {}, threading.Lock()
        self.hits = self.misses = 0

    def get(self, key):
        with self.lock:
            entry = self.items.get(key)
            if entry and self.clock() < entry[0]:
                self.hits += 1
                return entry[1]
            self.items.pop(key, None)
            self.misses += 1
            return None

    def put(self, key, value, ttl_seconds):
        with self.lock:
            self.items[key] = (self.clock() + ttl_seconds, value)

    def clear(self):
        with self.lock:
            self.items.clear()
