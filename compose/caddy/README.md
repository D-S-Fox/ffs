# Caddy local TLS certificate

The Caddyfile uses `tls internal`. Caddy creates a local certificate authority
and issues certificates for the configured hostnames. This does not use a
public CA. Browsers and apps trust those certificates only after the CA's
**root certificate** is installed on each client device.

## Install it on this Linux host

Start Caddy and let it load the Caddyfile first. From any directory in the
repository, run:

```sh
./compose/caddy/install-root-ca.sh
```

The script copies `/data/caddy/pki/authorities/local/root.crt` from the running
Caddy container and installs it in the host's system trust store. It supports
Debian/Ubuntu (`update-ca-certificates`) and Fedora/RHEL family systems
(`update-ca-trust`). It does not save a certificate file in the repository.

Firefox may use its own certificate store. If it still reports an untrusted
certificate, import the root certificate into Firefox under **Settings → Privacy
& Security → Certificates → View Certificates → Authorities → Import**. Other
computers and mobile devices also need the root certificate installed on each
device. To export a copy for another device, run this from the repository root
and transfer the resulting public certificate securely:

```sh
sudo podman compose --env-file compose/.env \
  -f compose/caddy/compose.yml exec -T caddy \
  cat /data/caddy/pki/authorities/local/root.crt > caddy-local-root.crt
```

Only distribute `root.crt`, which is a public certificate. Never copy or share
Caddy's CA private key. Keep Caddy's mounted `/data` directory persistent and
protected: it contains that private key and the issued certificates. If the data
directory is replaced and Caddy creates a new CA, install the new root
certificate on clients again.
