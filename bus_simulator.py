"""A cycle-based simulator for a shared bus and two arbitration policies."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence


@dataclass(frozen=True)
class Request:
    master: str
    arrival: int
    duration: int


@dataclass(frozen=True)
class Transfer:
    master: str
    arrival: int
    start: int
    end: int
    duration: int

    @property
    def wait(self) -> int:
        return self.start - self.arrival


def validate_requests(requests: Iterable[Request], masters: Sequence[str]) -> List[Request]:
    """Check and normalize workload requests."""
    master_set = set(masters)
    if not masters or len(master_set) != len(masters):
        raise ValueError("masters must contain at least one unique master name")
    normalized = list(requests)
    for request in normalized:
        if request.master not in master_set:
            raise ValueError("request references unknown master: {}".format(request.master))
        if request.arrival < 0:
            raise ValueError("arrival must be zero or greater")
        if request.duration <= 0:
            raise ValueError("duration must be greater than zero")
    return normalized


def simulate(
    requests: Iterable[Request],
    masters: Sequence[str],
    policy: str = "fixed",
    priorities: Dict[str, int] | None = None,
) -> List[Transfer]:
    """Simulate non-preemptive bus transfers and return them in execution order."""
    policy = policy.lower().replace("_", "-")
    if policy not in ("fixed", "round-robin"):
        raise ValueError("policy must be 'fixed' or 'round-robin'")
    pending = validate_requests(requests, masters)
    # Stable sequence number resolves ties for requests from the same master.
    pending = sorted(enumerate(pending), key=lambda pair: (pair[1].arrival, pair[0]))
    queue = []
    now = 0
    transfers: List[Transfer] = []
    last_rr_index = -1
    priority_map = priorities or {master: index for index, master in enumerate(masters)}
    if policy == "fixed":
        missing = [master for master in masters if master not in priority_map]
        if missing:
            raise ValueError("missing priority for master(s): " + ", ".join(missing))

    next_request = 0
    while next_request < len(pending) or queue:
        while next_request < len(pending) and pending[next_request][1].arrival <= now:
            sequence, request = pending[next_request]
            queue.append((sequence, request))
            next_request += 1
        if not queue:
            now = pending[next_request][1].arrival
            continue

        if policy == "fixed":
            sequence, chosen = min(
                queue, key=lambda item: (priority_map[item[1].master], item[1].arrival, item[0])
            )
        else:
            master_index = {master: index for index, master in enumerate(masters)}
            eligible = [
                item for item in queue
                if master_index[item[1].master] > last_rr_index
            ]
            if not eligible:
                eligible = queue
            sequence, chosen = min(
                eligible,
                key=lambda item: (master_index[item[1].master], item[1].arrival, item[0]),
            )
            last_rr_index = master_index[chosen.master]

        queue.remove((sequence, chosen))
        start = now
        end = start + chosen.duration
        transfers.append(Transfer(chosen.master, chosen.arrival, start, end, chosen.duration))
        now = end

    return transfers


def summarize(transfers: Sequence[Transfer]) -> Dict[str, float]:
    """Return elapsed cycles, busy cycles, utilization percentage, and average wait."""
    if not transfers:
        return {"elapsed_cycles": 0, "busy_cycles": 0, "utilization_percent": 0.0, "average_wait": 0.0}
    elapsed = max(item.end for item in transfers) - min(item.arrival for item in transfers)
    busy = sum(item.duration for item in transfers)
    average_wait = sum(item.wait for item in transfers) / len(transfers)
    utilization = (busy / elapsed * 100.0) if elapsed else 0.0
    return {
        "elapsed_cycles": elapsed,
        "busy_cycles": busy,
        "utilization_percent": utilization,
        "average_wait": average_wait,
    }


def fairness(transfers: Sequence[Transfer]):
    """Return (average wait per master, Jain's index of those averages)."""
    waits: Dict[str, List[int]] = {}
    for item in transfers:
        waits.setdefault(item.master, []).append(item.wait)
    averages = {master: sum(w) / len(w) for master, w in waits.items()}
    squares = sum(a * a for a in averages.values())
    index = sum(averages.values()) ** 2 / (len(averages) * squares) if squares else 1.0
    return averages, index
