"""
Este módulo implementa un limitador de tasa utilizando el algoritmo de "leaky bucket".
Proporciona una clase LeakyBucket para gestionar el estado del limitador de tasa y una
clase RateLimiterRegistry para almacenar y recuperar instancias de LeakyBucket basadas en claves
"""

import time
import threading

class LeakyBucket:
    def __init__(self, capacity: int, leak_rate: float):
        self.capacity = capacity
        self.leak_rate = leak_rate
        self.queue_level = 0.0
        self.last_check = time.monotonic()
        self._lock = threading.Lock()

    def allow(self, units: float = 1.0) -> bool:
        with self._lock:
            now = time.monotonic()
            elapsed = now - self.last_check
            leaked = elapsed * self.leak_rate
            self.queue_level = max(0.0, self.queue_level - leaked)
            self.last_check = now

            if self.queue_level + units <= self.capacity:
                self.queue_level += units
                return True
            return False

class RateLimiterRegistry:
    def __init__(self):
        self.leaky_buckets = {}
        self._lock = threading.Lock()

    def get_leaky_bucket(self, key: str, capacity: int, leak_rate: float) -> LeakyBucket:
        with self._lock:
            bucket = self.leaky_buckets.get(key)
            if bucket is None:
                bucket = LeakyBucket(capacity=capacity, leak_rate=leak_rate)
                self.leaky_buckets[key] = bucket
            return bucket

rate_limiter_registry = RateLimiterRegistry()