#!/bin/sh
set -eu

AI_SERVICE_FRONTEND_ORIGIN=http://frontend:80
if [ "${AI_SERVICE_FRONTEND_DEV_SERVER:-0}" = 1 ]; then
    AI_SERVICE_FRONTEND_ORIGIN=http://host.docker.internal:4204
fi
export AI_SERVICE_FRONTEND_ORIGIN
envsubst '${AI_SERVICE_FRONTEND_ORIGIN}' < /etc/nginx/ai-service-gateway.conf.template > /etc/nginx/conf.d/default.conf

upstream=${KOCHWIKI_MCP_URL:-}
if [ -z "$upstream" ]; then
    exit 0
fi

case "$upstream" in
    *[[:space:]]*) echo 'KOCHWIKI_MCP_URL must not contain whitespace' >&2; exit 1 ;;
esac
if ! printf '%s\n' "$upstream" | LC_ALL=C grep -Exq 'https?://([a-zA-Z0-9.-]+|\[[a-fA-F0-9:]+\])(:[0-9]{1,5})?([/?][a-zA-Z0-9._~%/?:&=+@!(),-]*)?'; then
    echo 'KOCHWIKI_MCP_URL must be an HTTP(S) endpoint without credentials or a fragment' >&2
    exit 1
fi

case "${upstream#*://}" in
    */*) ;;
    *\?*) upstream="${upstream%%\?*}/?${upstream#*\?}" ;;
    *) upstream="$upstream/" ;;
esac

private_ip=$(getent ahostsv4 ai-service-private-gateway | awk 'NR == 1 {print $1}')
test -n "$private_ip"
cat > /etc/nginx/conf.d/mcp-relay.conf <<EOF
server {
    listen ${private_ip}:80;
    resolver 127.0.0.11 valid=10s ipv6=off;

    location = /mcp/ {
        set \$mcp_upstream "${upstream}";
        proxy_pass \$mcp_upstream;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
        proxy_buffering off;
        proxy_next_upstream off;
        proxy_read_timeout 60s;
        proxy_ssl_server_name on;
        proxy_ssl_verify on;
        proxy_ssl_trusted_certificate /etc/ssl/certs/ca-certificates.crt;
    }

    location / { return 404; }
}
EOF
