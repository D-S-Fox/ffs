# Compose stacks

The stacks are stored in separate directories and share the external Podman
network `ffs-backend`, allowing connected services to reach one another by
Compose service name. Run commands from the repository root.

## First setup

Keep the existing `compose/.env`; add or adjust values using
[`compose/.env.example`](.env.example). It contains the host paths, UID/GID, time
zone, and LAN subnet used by the stacks. `ACTUAL_DATA_DIR` defaults to Actual's
current `/home/containers/actual` data path.

This host currently runs rootful Podman, so the examples use `sudo`. If you
switch to rootless Podman, omit `sudo` consistently. The network and containers
must belong to the same Podman user.

Create the shared network once, then start the core stacks:

```sh
sudo podman network exists ffs-backend || sudo podman network create ffs-backend
sudo podman compose --env-file compose/.env -f compose/plex/compose.yml up -d
sudo podman compose --env-file compose/.env -f compose/misc/actual/compose.yml up -d
sudo podman compose --env-file compose/.env -f compose/misc/mealie/compose.yml up -d
```

AdGuard and Caddy are optional stacks:

```sh
sudo podman compose --env-file compose/.env -f compose/adguard/compose.yml up -d
sudo podman compose --env-file compose/.env -f compose/caddy/compose.yml up -d
```

To stop a stack, use the same command and replace `up -d` with `down`, for
example:

```sh
sudo podman compose --env-file compose/.env -f compose/plex/compose.yml down
```

## Add a service

1. Add a directory under `compose/` with a `compose.yml`.
2. Attach the service to the external `backend` network declared at the bottom
   of the file. Keep persistent data under `${CONTAINER_BASE_DIR}`.
3. Start or stop it with `sudo podman compose --env-file compose/.env -f <path-to-compose.yml> up -d`.
4. If Caddy is enabled, add a site to `compose/caddy/conf/Caddyfile` and point
   `reverse_proxy` at the Compose service name and its container port.

Plex stays on host networking for discovery. qBittorrent stays separate because
it uses a VPN container and elevated privileges; review its VPN firewall and
networking before attaching it to the shared network.

## AdGuard and Caddy notes

AdGuard publishes DNS on host port 53 and its first-run UI on port 3000. The
temporary admin mapping on 8081 can be removed after setup. DHCP is not enabled.
Before switching clients or your router to this DNS server, confirm port 53 is
free on the host and configure local DNS records for the names in the Caddyfile
to point at the host running Caddy.

Caddy is optional. It listens on 80/443 and uses its internal CA for the current
`.lan`/`.home` sites, so clients must trust Caddy's root certificate to avoid
browser certificate warnings. It proxies services on `ffs-backend` by service
name, and Plex/qBittorrent through Podman's host gateway. AdGuard's UI is
available on the network after initial setup.

## Port inventory

Regenerate the Markdown service and host-port table after changing a stack:

```sh
uv run --project scripts/compose-inventory \
  python scripts/compose-inventory/compose_inventory.py \
  --output compose/services.md
```

The report lists host-to-container port mappings and flags repeated published
host port/protocol pairs. Host-networked services are marked because Compose
does not declare their individual listening ports in `ports:`.
