#!/bin/sh
# Builds the site from /app/config (mounted volume) when settings or version change, then runs nginx.
set -e
cd /app
python3 in3ctor.py container-start
exec nginx -g 'daemon off;'
