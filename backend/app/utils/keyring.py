"""KeyRing — rotate through multiple API keys for rate-limit avoidance.

Each key tracks when it was last rate-limited. get_key() returns the
first key not in cooldown, or the one with the shortest remaining cooldown.
"""
import time
from typing import Optional


class KeyState:
    def __init__(self, key: str):
        self.key = key
        self.rate_limited_at: float = 0.0
        self.cooldown: float = 0.0

    @property
    def is_blocked(self) -> bool:
        if self.rate_limited_at == 0:
            return False
        return (time.time() - self.rate_limited_at) < self.cooldown

    @property
    def remaining_cooldown(self) -> float:
        if self.rate_limited_at == 0:
            return 0.0
        remaining = self.cooldown - (time.time() - self.rate_limited_at)
        return max(0.0, remaining)

    def mark_rate_limited(self, cooldown: float = 60.0) -> None:
        self.rate_limited_at = time.time()
        self.cooldown = cooldown

    def mark_success(self) -> None:
        self.rate_limited_at = 0.0
        self.cooldown = 0.0


class KeyRing:
    """Holds multiple API keys for the same provider, rotating as needed."""

    def __init__(self, keys: list[str]):
        self._states = [KeyState(k) for k in keys if k]

    @property
    def has_keys(self) -> bool:
        return len(self._states) > 0

    @property
    def key_count(self) -> int:
        return len(self._states)

    def get_key(self) -> Optional[str]:
        if not self._states:
            return None

        unblocked = [s for s in self._states if not s.is_blocked]
        if unblocked:
            return unblocked[0].key

        best = min(self._states, key=lambda s: s.remaining_cooldown)
        return best.key

    def mark_rate_limited(self, key: str, cooldown: float = 60.0) -> None:
        for s in self._states:
            if s.key == key:
                s.mark_rate_limited(cooldown)
                return

    def mark_success(self, key: str) -> None:
        for s in self._states:
            if s.key == key:
                s.mark_success()
                return

    @classmethod
    def from_env(cls, raw: Optional[str]) -> "KeyRing":
        """Parse comma-separated keys from env var."""
        if not raw:
            return cls([])
        keys = [k.strip() for k in raw.split(",") if k.strip()]
        return cls(keys)
