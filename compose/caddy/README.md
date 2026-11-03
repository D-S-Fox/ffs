# Caddy local TLS certificate

The Caddyfile uses `tls internal`. Caddy creates a local certificate authority
and issues certificates for the configured hostnames. Each client must trust
the CA root certificate to avoid browser warnings.

## Export the root certificate for clients

Start Caddy and let it load the Caddyfile, then run this on the server from the
repository root:

```sh
./compose/caddy/install-root-ca.sh
```

The script copies the public certificate from the running Caddy container to
`~/caddy-local-root.crt` and prints an `scp` command and system trust-store
commands for Debian/Ubuntu and Fedora/RHEL clients. It accepts an optional
output path:

```sh
./compose/caddy/install-root-ca.sh /path/to/caddy-local-root.crt
```

Run the printed `scp` command on the server, replacing `USER` and `CLIENT`.
Then run the matching install command on the client. Reconnect or restart
browsers after installing the certificate.

Firefox may use a separate certificate store. If it still reports an
untrusted certificate, import `caddy-local-root.crt` under **Settings → Privacy
& Security → Certificates → View Certificates → Authorities → Import**.

Only distribute `root.crt`, which is a public certificate. Never copy or share
Caddy's CA private key. Keep Caddy's mounted `/data` directory persistent and
protected: it contains that private key and the issued certificates. If the
data directory is replaced and Caddy creates a new CA, export and install the
new root certificate on clients again.
