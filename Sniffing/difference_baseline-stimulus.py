import re
from collections import defaultdict

def parse_candump(filename):
    # Stores unique values seen for each byte position: {can_id: {byte_idx: set_of_ints}}
    id_bytes = defaultdict(lambda: defaultdict(set))
    line_pattern = re.compile(r'can\d+\s+([0-9A-Fa-f]+)\s+\[\d+\]\s+((?:[0-9A-Fa-f]{2}\s*)+)')

    with open(filename, 'r') as f:
        for line in f:
            match = line_pattern.search(line)
            if match:
                can_id = match.group(1).upper()
                data_bytes = [int(b, 16) for b in match.group(2).split()]
                for idx, val in enumerate(data_bytes):
                    id_bytes[can_id][idx].add(val)
    return id_bytes

baseline = parse_candump('baseline.txt')
active = parse_candump('throttle.txt')

print(f"{'CAN ID':<8} | {'Changed Bytes (Min -> Max during throttle)'}")
print("-" * 60)

for can_id, active_bytes in sorted(active.items()):
    changes = []
    for idx, active_vals in active_bytes.items():
        base_vals = baseline.get(can_id, {}).get(idx, set())
        # Ignore bytes that behaved identically in baseline (static, or full 0-255 counters/CRCs)
        new_vals = active_vals - base_vals
        if new_vals and len(base_vals) < 16:  # Filters out noisy 4-bit counters & 8-bit CRCs
            changes.append(f"Byte[{idx}]: {min(active_vals):02X}->{max(active_vals):02X} ({min(active_vals)}->{max(active_vals)})")
    
    if changes:
        print(f"0x{can_id:<6} | {', '.join(changes)}")
