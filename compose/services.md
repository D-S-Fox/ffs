| Stack | Service | Image | Published ports (host → container) | Network | Conflicts |
|---|---|---|---|---|---|
| adguard | adguard-home | docker.io/adguard/adguardhome:latest | 53 → 53/tcp, 53 → 53/udp, 3000 → 3000/tcp, 8081 → 80/tcp | backend | — |
| caddy | caddy | docker.io/library/caddy:2-alpine | 80 → 80/tcp, 443 → 443/tcp, 443 → 443/udp | backend | — |
| misc/actual | actual-server | docker.io/actualbudget/actual-server:latest | 5006 → 5006/tcp | backend | — |
| misc/mealie | mealie | docker.io/hkotel/mealie:latest | 9925 → 9000/tcp | backend | — |
| plex | plex | lscr.io/linuxserver/plex:latest | Host mode (ports not declared in Compose) | mode: host | — |
| plex | qbittorrent | dyonr/qbittorrentvpn | 8080 → 8080/tcp | default | — |
| plex | sonarr | lscr.io/linuxserver/sonarr:latest | 8989 → 8989/tcp | backend | — |
| plex | sonarr-anime | lscr.io/linuxserver/sonarr:latest | 8990 → 8989/tcp | backend | — |
| plex | radarr | lscr.io/linuxserver/radarr:latest | 7878 → 7878/tcp | backend | — |
| plex | prowlarr | lscr.io/linuxserver/prowlarr:latest | 9696 → 9696/tcp | backend | — |
| plex | jackett | lscr.io/linuxserver/jackett:latest | 9117 → 9117/tcp | backend | — |
| plex | flaresolverr | ghcr.io/flaresolverr/flaresolverr:latest | 8191 → 8191/tcp | backend | — |
| plex | seerr | ghcr.io/seerr-team/seerr:latest | 5055 → 5055/tcp | backend | — |
| plex | cleanuparr | ghcr.io/cleanuparr/cleanuparr:latest | 11011 → 11011/tcp | backend | — |
