#!/usr/bin/env python3
"""Print base64 of an audio file (one line, no wrapping) for pasting into endpoint tester."""
import sys
import base64

if len(sys.argv) < 2:
    print("Usage: python3 audio_to_base64.py <audio.mp3>", file=sys.stderr)
    print("Then paste the output into the 'Audio Base64 Format' field.", file=sys.stderr)
    sys.exit(1)

path = sys.argv[1]
try:
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
except FileNotFoundError:
    print(f"Error: File not found: {path}", file=sys.stderr)
    sys.exit(1)

# Single line, no wrapping (avoids paste/truncation issues)
print(b64)
