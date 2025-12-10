#!/usr/bin/env python3
from typing import List, Dict


class CacheSimulator:
    def __init__(self, cache_size_bytes: int, block_size: int, associativity: int, replacement_policy: str):
        if cache_size_bytes <= 0 or block_size <= 0 or associativity <= 0:
            raise ValueError("cache_size_bytes, block_size and associativity must be positive integers.")

        self.cache_size = int(cache_size_bytes)
        self.block_size = int(block_size)
        self.associativity = int(associativity)
        self.replacement_policy = str(replacement_policy).upper()

        self.num_sets = self.cache_size // (self.block_size * self.associativity)
        if self.num_sets == 0:
            raise ValueError("Configuration leads to zero cache sets. Check cache_size, block_size, and associativity.")

        self.cache = [[] for _ in range(self.num_sets)]
        self.hits = 0
        self.misses = 0

    def access(self, address: int) -> bool:
        """Simulates a memory access and returns True for a hit, False for a miss."""
        if address < 0:
            raise ValueError("Address must be a non-negative integer.")

        block_number = address // self.block_size
        set_index = block_number % self.num_sets
        cache_set = self.cache[set_index]

        if block_number in cache_set:
            self.hits += 1
            # update LRU position if needed
            if self.replacement_policy == "LRU":
                cache_set.remove(block_number)
                cache_set.append(block_number)
            return True
        else:
            self.misses += 1
            # eviction if full
            if len(cache_set) >= self.associativity:
                if self.replacement_policy == "RANDOM":
                    import random
                    evicted = cache_set.pop(random.randrange(len(cache_set)))
                else:
                    # FIFO and LRU both evict the oldest entry at index 0 here
                    evicted = cache_set.pop(0)
                # (we don't currently use evicted value, but it's available if needed)
            cache_set.append(block_number)
            return False

    def stats(self) -> Dict[str, object]:
        """Calculates and returns the simulation statistics."""
        total = self.hits + self.misses
        hit_rate = (self.hits / total) if total > 0 else 0.0
        miss_rate = (self.misses / total) if total > 0 else 0.0

        return {
            "Hits": self.hits,
            "Misses": self.misses,
            "Total Accesses": total,
            "Hit Rate": f"{hit_rate * 100:.2f}%",
            "Miss Rate": f"{miss_rate * 100:.2f}%",
        }


def parse_trace_text(text: str) -> List[int]:
    """Parses multiline text into a list of integer addresses."""
    addresses: List[int] = []
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            addresses.append(int(line))
        except ValueError:
            # ignore invalid lines
            continue
    return addresses


if __name__ == "__main__":
    try:
        cache = CacheSimulator(
            cache_size_bytes=1024,
            block_size=16,
            associativity=2,
            replacement_policy="LRU"
        )

        trace_data = """
        0
        16
        32
        0
        48
        16
        64
        32
        0
        """

        addresses = parse_trace_text(trace_data)

        print(f"--- Cache Simulation ({cache.replacement_policy}) ---")
        print(f"Config: Size={cache.cache_size}B, Block={cache.block_size}B, Assoc={cache.associativity}, Sets={cache.num_sets}")
        print("-" * 40)

        for i, addr in enumerate(addresses):
            hit = cache.access(addr)
            status = "HIT" if hit else "MISS"
            print(f"Access {i+1}: Address={addr}, Result: {status}")

        print("-" * 40)
        print("Final Statistics:")
        final_stats = cache.stats()
        for key, value in final_stats.items():
            print(f"{key}: {value}")

    except ValueError as e:
        print(f"Error: {e}")
