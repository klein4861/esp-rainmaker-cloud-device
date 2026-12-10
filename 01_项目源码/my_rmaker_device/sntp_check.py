# -*- coding: utf-8 -*-
import serial, time, io, sys

PORT = "COM20"
DURATION = 75
OUT = "D:/Projects/my_rmaker_device/sntp_check.log"

ser = serial.Serial(PORT, 115200, timeout=0.2)
deadline = time.time() + DURATION
chunks = []
try:
    while time.time() < deadline:
        d = ser.read(8192)
        if d:
            chunks.append(d)
finally:
    ser.close()

raw = b"".join(chunks)
text = raw.decode("utf-8", "replace")
io.open(OUT, "w", encoding="utf-8").write(text)

print("captured bytes: %d" % len(raw))
lines = text.split("\n")
print("total lines: %d" % len(lines))
print("--- key lines ---")
for ln in lines:
    s = ln.strip()
    if ("SNTP" in s) or ("time series" in s) or ("sntp" in s.lower() and "server" in s.lower()):
        print("[KEY]", s)
print("--- sensor / mqtt lines ---")
for ln in lines:
    s = ln.strip()
    if s.startswith("I (") and (("Raw:" in s) or ("MQTT" in s)):
        print("   ", s[:120])
print("--- last 12 lines ---")
for ln in lines[-12:]:
    print(ln.rstrip()[:150])