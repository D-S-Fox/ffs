#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_root"

compose_file="compose/caddy/compose.yml"
env_file="compose/.env"
output_cert="${1:-${HOME}/caddy-local-root.crt}"

if [[ ! -f "$env_file" ]]; then
  printf 'Missing %s. Create it from compose/.env.example first.\n' "$env_file" >&2
  exit 1
fi

mkdir -p "$(dirname -- "$output_cert")"
temporary_cert="$(mktemp)"
trap 'rm -f "$temporary_cert"' EXIT

printf 'Copying Caddy root certificate from the running container...\n'
sudo podman compose --env-file "$env_file" -f "$compose_file" \
  exec -T caddy cat /data/caddy/pki/authorities/local/root.crt > "$temporary_cert"

if ! grep -q -- '-----BEGIN CERTIFICATE-----' "$temporary_cert"; then
  printf 'No PEM certificate was returned. Check that Caddy is running.\n' >&2
  exit 1
fi

install -m 0644 "$temporary_cert" "$output_cert"

printf '\nExported public root certificate to: %s\n' "$output_cert"
printf '\nFrom this server, copy it to a client machine:\n'
printf '  scp %q USER@CLIENT:/tmp/caddy-local-root.crt\n' "$output_cert"
printf 'Replace USER and CLIENT with the client login and hostname or IP.\n'

printf '\nOn a Debian/Ubuntu client, run:\n'
printf '  sudo install -D -m 0644 /tmp/caddy-local-root.crt /usr/local/share/ca-certificates/caddy-local-root.crt && sudo update-ca-certificates\n'

printf '\nOn a Fedora/RHEL client, run:\n'
printf '  sudo install -D -m 0644 /tmp/caddy-local-root.crt /etc/pki/ca-trust/source/anchors/caddy-local-root.crt && sudo update-ca-trust extract\n'

printf '\nFirefox may need the certificate imported separately; see compose/caddy/README.md.\n'
