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

Create the shared network once, then start groups from the main Compose file.
The `core` profile starts AdGuard Home and Caddy:

```sh
sudo podman network exists ffs-backend || sudo podman network create ffs-backend
sudo podman compose --env-file compose/.env -f compose/compose.yml --profile core up -d
```

Start the application and Plex groups when wanted:

```sh
sudo podman compose --env-file compose/.env -f compose/compose.yml --profile apps --profile plex up -d
```

Compose groups use `--profile`; the group name is not a positional subcommand.
You can start any combination by passing multiple `--profile` options. The
available groups are `core` (AdGuard Home and Caddy), `apps` (Actual Budget
and Mealie), and `plex` (Plex, qBittorrent, Sonarr, Radarr, Prowlarr, Jackett,
FlareSolverr, Seerr, and Cleanuparr).

When moving from the previous per-stack commands, stop those existing stacks
once before using the main file. The main file gives them one Compose project
name, so otherwise Podman may try to start duplicates or bind ports that the
old containers still hold. Stopping the stacks preserves their bind-mounted
data.

## Add a service

1. Add the service to its stack file under `compose/`; attach it to the
   external `backend` network if it needs to communicate with Caddy.
2. Add an entry to `compose/compose.yml` using `extends` to reference the
   stack service, and assign it to a profile group.
3. Keep persistent data under `${CONTAINER_BASE_DIR}`.
4. Start it with `sudo podman compose --env-file compose/.env -f compose/compose.yml --profile <group> up -d`.
5. If Caddy is enabled, add a site to `compose/caddy/conf/Caddyfile` and point
   `reverse_proxy` at the Compose service name and its container port.

Plex stays on host networking for discovery. qBittorrent stays separate because
it uses a VPN container and elevated privileges; review its VPN firewall and
networking before attaching it to the shared network.

## AdGuard DNS and Caddy reverse proxy

Give the server a stable LAN address first (a DHCP reservation on the router is
recommended). AdGuard publishes DNS on host port 53 and its first-run UI on
`http://<server-LAN-IP>:3000`; after setup, its admin UI is available on
`http://<server-LAN-IP>:8081`. DHCP is not enabled in this stack.

In AdGuard Home, open **Filters → DNS rewrites** and add a rewrite from
`*.fox.lan` to the server's LAN IP. This sends all the service names in the
Caddyfile to Caddy. Configure your router's DHCP DNS setting to hand out the
AdGuard server IP, then renew client leases (or set that DNS server manually on
one client to try it first). Do not enable AdGuard DHCP unless you intend to
replace the router's DHCP service. Confirm host port 53 is free before starting
AdGuard.

Caddy listens on ports 80/443, terminates HTTPS, and proxies to services on
`ffs-backend` by Compose service name, and Plex/qBittorrent through Podman's
host gateway. Use URLs such as `https://actual.fox.lan` and
`https://mealie.fox.lan`. Caddy uses its internal CA, so install the root
certificate on each client that should trust these HTTPS sites. Start Caddy and
let it load the config before running `./compose/caddy/install-root-ca.sh` on
the server. The script exports the public root certificate and prints commands
to copy it to client machines and add it to their system trust stores. If you
want to test routing before setting up trust, `http://actual.fox.lan` uses
Caddy on port 80.

The direct service ports remain available for recovery: Actual on 5006 and
Mealie on 9925. AdGuard's initial setup page uses port 3000 and its admin UI
uses port 8081.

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
