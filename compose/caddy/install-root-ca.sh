#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"

compose_file="compose/caddy/compose.yml"
env_file="compose/.env"
temporary_cert="$(mktemp)"
trap 'rm -f "$temporary_cert"' EXIT

if [[ ! -f "$env_file" ]]; then
  printf 'Missing %s. Create it from compose/.env.example first.\n' "$env_file" >&2
  exit 1
fi

printf 'Reading Caddy root certificate from the running container...\n'
sudo podman compose --env-file "$env_file" -f "$compose_file" \
  exec -T caddy cat /data/caddy/pki/authorities/local/root.crt > "$temporary_cert"

if ! grep -q -- '-----BEGIN CERTIFICATE-----' "$temporary_cert"; then
  printf 'No PEM certificate was returned. Check that Caddy is running and has loaded its config.\n' >&2
  exit 1
fi

if command -v update-ca-certificates >/dev/null 2>&1; then
  trust_directory=/usr/local/share/ca-certificates
  trust_command=(update-ca-certificates)
elif command -v update-ca-trust >/dev/null 2>&1; then
  trust_directory=/etc/pki/ca-trust/source/anchors
  trust_command=(update-ca-trust extract)
else
  printf 'Unsupported system trust store. See compose/caddy/README.md for manual steps.\n' >&2
  exit 1
fi

sudo install -D -m 0644 "$temporary_cert" "$trust_directory/caddy-local-root.crt"
sudo "${trust_command[@]}"
printf 'Installed Caddy Local Authority in the system trust store.\n'
printf 'Firefox may need the root certificate imported separately; see compose/caddy/README.md.\n'
