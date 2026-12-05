#!/usr/bin/env sh
# in3ctor installer for Linux and macOS.  Usage:  ./install.sh   (any arguments are passed to "in3ctor.py setup")
set -e
cd "$(dirname "$0")"
PY=""
for c in python3 python; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)' 2>/dev/null; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  echo "Python 3.10 or newer is required."
  echo "  Ubuntu/Debian: sudo apt install python3"
  echo "  macOS:         brew install python   (or download from python.org)"
  exit 1
fi
exec "$PY" in3ctor.py setup "$@"
