# -*- coding: utf-8 -*-
# sitecustomize.py — auto-loaded by Python before your app
# Forces UTF-8 on Windows so emoji/Unicode never crash the app
import sys
import os

os.environ["PYTHONIOENCODING"] = "utf-8"

if sys.platform == "win32":
    import io
    if hasattr(sys.stdout, "buffer"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "buffer"):
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")