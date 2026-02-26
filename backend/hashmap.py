"""
Deterministic hash-based iteration order for Python dicts.

Reorders dictionary values by distributing keys into buckets using a
32-bit string hash, then iterating buckets 0 .. capacity-1 in order.
Within each bucket, entries preserve their original insertion order.
"""


def _string_hashcode(s):
    h = 0
    for c in s:
        h = (31 * h + ord(c)) & 0xFFFFFFFF
    if h >= 0x80000000:
        h -= 0x100000000
    return h


def _spread(h):
    h_unsigned = h & 0xFFFFFFFF
    return (h_unsigned ^ (h_unsigned >> 16)) & 0xFFFFFFFF


def _final_capacity(n):
    cap = 16
    threshold = int(cap * 0.75)
    while n > threshold:
        cap *= 2
        threshold = int(cap * 0.75)
    return cap


def hashmap_values(d):
    if not d:
        return []
    cap = _final_capacity(len(d))
    buckets = [[] for _ in range(cap)]
    for key, value in d.items():
        h = _string_hashcode(key)
        idx = _spread(h) & (cap - 1)
        buckets[idx].append(value)
    result = []
    for bucket in buckets:
        result.extend(bucket)
    return result
