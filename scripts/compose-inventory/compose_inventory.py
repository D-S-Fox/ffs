"""Generate a Markdown inventory of Compose services and published ports."""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_COMPOSE_DIR = REPO_ROOT / "compose"
INTERPOLATION = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}")


def resolve_default(value: str) -> str:
    """Resolve Compose ${VAR:-default} forms without reading local env files."""

    return INTERPOLATION.sub(lambda match: match.group(2) or match.group(0), value)


def port_details(port: Any) -> tuple[str | None, str, str] | None:
    """Return (published host port, protocol, rendered mapping) for a port."""

    if isinstance(port, dict):
        target = str(port.get("target", "?"))
        published = port.get("published")
        protocol = str(port.get("protocol", "tcp"))
        host_port = resolve_default(str(published)) if published is not None else None
        host_ip = str(port.get("host_ip", ""))
        bind = f"{host_ip}:" if host_ip else ""
        rendered = f"{bind}{host_port or '—'} → {target}/{protocol}"
        return host_port, protocol, rendered

    if not isinstance(port, (str, int)):
        return None

    spec = str(port)
    if "/" in spec:
        spec, protocol = spec.rsplit("/", 1)
    else:
        protocol = "tcp"
    spec = resolve_default(spec)
    parts = spec.rsplit(":", 2)

    if len(parts) == 1:
        return None, protocol, f"— → {parts[0]}/{protocol}"
    if len(parts) == 2:
        host_ip = ""
        published, target = parts
    else:
        host_ip, published, target = parts

    rendered = f"{host_ip + ':' if host_ip else ''}{published} → {target}/{protocol}"
    return published, protocol, rendered


def markdown_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", " ")


def stack_name(compose_file: Path, compose_dir: Path) -> str:
    relative = compose_file.parent.relative_to(compose_dir)
    return relative.as_posix() if relative.parts else "."


def collect_services(compose_dir: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    for compose_file in sorted(compose_dir.rglob("compose.y*ml")):
        with compose_file.open(encoding="utf-8") as stream:
            document = yaml.safe_load(stream) or {}
        services = document.get("services", {})
        if not isinstance(services, dict):
            continue

        for service_name, service in services.items():
            if not isinstance(service, dict):
                continue

            ports = [
                details
                for item in service.get("ports", [])
                if (details := port_details(item)) is not None
            ]
            published = [details[0] for details in ports if details[0] is not None]
            bindings = [
                (details[0], details[1]) for details in ports if details[0] is not None
            ]
            port_text = ", ".join(details[2] for details in ports) or "—"

            network_mode = service.get("network_mode")
            if network_mode:
                if network_mode == "host" and not ports:
                    port_text = "Host mode (ports not declared in Compose)"
                network_text = f"mode: {network_mode}"
            else:
                networks = service.get("networks", {})
                if isinstance(networks, list):
                    network_names = networks
                elif isinstance(networks, dict):
                    network_names = list(networks)
                else:
                    network_names = []
                network_text = ", ".join(map(str, network_names)) or "default"

            rows.append(
                {
                    "stack": stack_name(compose_file, compose_dir),
                    "service": str(service_name),
                    "image": str(service.get("image", "—")),
                    "ports": port_text,
                    "network": network_text,
                    "published": ",".join(published),
                    "bindings": bindings,
                }
            )

    return rows


def render_markdown(rows: list[dict[str, str]]) -> str:
    port_owners: dict[tuple[str, str], list[str]] = defaultdict(list)
    for row in rows:
        for port, protocol in row["bindings"]:
            owner = f"{row['stack']}/{row['service']}"
            port_owners[(port, protocol)].append(owner)

    lines = [
        "| Stack | Service | Image | Published ports (host → container) | Network | Conflicts |",
        "|---|---|---|---|---|---|",
    ]
    for row in rows:
        collisions = []
        for port, protocol in row["bindings"]:
            owners = port_owners.get((port, protocol), [])
            if len(owners) > 1:
                collisions.append(f"{port}/{protocol}: {', '.join(owners)}")

        values = [
            row["stack"],
            row["service"],
            row["image"],
            row["ports"],
            row["network"],
            "; ".join(collisions) or "—",
        ]
        lines.append("| " + " | ".join(markdown_cell(value) for value in values) + " |")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Print a Markdown inventory of Compose services and host ports."
    )
    parser.add_argument(
        "--compose-dir",
        type=Path,
        default=DEFAULT_COMPOSE_DIR,
        help="Compose directory to scan (default: %(default)s)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Write Markdown to this file instead of stdout.",
    )
    args = parser.parse_args()
    compose_dir = args.compose_dir.resolve()
    if not compose_dir.is_dir():
        parser.error(f"Compose directory does not exist: {compose_dir}")

    markdown = render_markdown(collect_services(compose_dir))
    if args.output:
        args.output.write_text(markdown, encoding="utf-8")
    else:
        sys.stdout.write(markdown)


if __name__ == "__main__":
    main()
