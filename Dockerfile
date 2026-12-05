# in3ctor tools site — nginx + the Python builder in one small image.
# Your settings live in /app/config (mount it as a volume); the site is rebuilt on start only when they change.
FROM nginx:1.27-alpine

RUN apk add --no-cache python3 py3-pillow \
 && rm -f /etc/nginx/conf.d/default.conf

WORKDIR /app
COPY . /app
COPY docker/nginx.conf /etc/nginx/conf.d/in3ctor.conf
RUN chmod +x /app/docker/entrypoint.sh \
 && python3 /app/in3ctor.py build \
 && find /app -name __pycache__ -prune -exec rm -rf {} +

EXPOSE 80
HEALTHCHECK --interval=30s --timeout=5s --start-period=180s CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
ENTRYPOINT ["/app/docker/entrypoint.sh"]
