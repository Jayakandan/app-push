#!/usr/bin/env python3
import os, pathlib, re, sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "decoded")
OLD_A = os.getenv("OLD_KEY_A_HEX", "").replace(" ", "").replace(":", "").upper()
OLD_B = os.getenv("OLD_KEY_B_HEX", "").replace(" ", "").replace(":", "").upper()
NEW_A = "5A4544444947"
NEW_B = "4954414C3031"

for name, value in (("OLD_KEY_A_HEX", OLD_A), ("OLD_KEY_B_HEX", OLD_B)):
    if value and (len(value) != 12 or not re.fullmatch(r"[0-9A-F]{12}", value)):
        raise SystemExit(f"{name} must be exactly 12 hexadecimal characters (6 bytes).")

files = list(ROOT.rglob("*.smali"))
if not files:
    raise SystemExit(f"No Smali files found under {ROOT}")

# Smali commonly represents a byte as a signed decimal literal or as a hex string.
def variants(hex_value):
    b = bytes.fromhex(hex_value)
    signed = [x if x < 128 else x - 256 for x in b]
    dec = r"\s*,?\s*".join(str(x) for x in signed)
    # Also match common contiguous hexadecimal text representations.
    return [hex_value.encode(), hex_value.lower().encode(), dec.encode()]

changed = []
for path in files:
    raw = path.read_bytes()
    updated = raw
    for old, new, label in ((OLD_A, NEW_A, "A"), (OLD_B, NEW_B, "B")):
        if not old:
            continue
        for old_v, new_v in zip(variants(old), variants(new)):
            if old_v in updated:
                updated = updated.replace(old_v, new_v)
                changed.append((str(path), label, old_v.decode(errors="replace")))
    if updated != raw:
        path.write_bytes(updated)

print(f"Scanned {len(files)} Smali files.")
if not OLD_A or not OLD_B:
    print("SCAN ONLY: Set OLD_KEY_A_HEX and OLD_KEY_B_HEX as repository variables, then rerun to patch.")
    for path in files:
        text = path.read_text(errors="ignore")
        # Print source lines that look like byte-array construction or hex key literals.
        for line_no, line in enumerate(text.splitlines(), 1):
            if re.search(r"(?i)(mifare|key.?a|key.?b|authenticate|hex|0x5a|0x45|0x44|0x49|0x47|0x4c|0x30|0x31)", line):
                print(f"{path}:{line_no}:{line.strip()}")
else:
    print(f"Replacement candidates changed: {len(changed)}")
    for item in changed:
        print("PATCHED", *item)
    if not changed:
        print("WARNING: No exact old-key byte sequence was found. The APK has NOT been confirmed patched.")
