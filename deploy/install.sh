#!/usr/bin/env bash
set -euo pipefail

if [[ ${EUID} -ne 0 ]]; then
  echo "Run this installer with sudo." >&2
  exit 1
fi

ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
INSTALL_DIR=/opt/kryezi-site-publisher

command -v python3 >/dev/null
python3 -m venv --help >/dev/null 2>&1 || {
  echo "python3-venv is required; install it through your OS package manager first." >&2
  exit 1
}

install -d -o root -g root -m 0755 "$INSTALL_DIR"
install -d -o kryezi-server -g kryezi-server -m 0700 \
  /home/kryezi-server/.local/state/kryezi-site-publisher
cp -a "$ROOT_DIR"/. "$INSTALL_DIR"/
python3 -m venv "$INSTALL_DIR/.venv"
"$INSTALL_DIR/.venv/bin/pip" install --require-virtualenv "$INSTALL_DIR"

install -o root -g root -m 0755 \
  "$ROOT_DIR/root-helper/kryezi-site-routing" \
  /usr/local/sbin/kryezi-site-routing
install -o root -g root -m 0440 \
  "$ROOT_DIR/deploy/kryezi-site-publisher.sudoers" \
  /etc/sudoers.d/kryezi-site-publisher
visudo -cf /etc/sudoers.d/kryezi-site-publisher

if [[ ! -f /etc/kryezi-site-publisher.env ]]; then
  install -o root -g kryezi-server -m 0640 \
    "$ROOT_DIR/deploy/kryezi-site-publisher.env.example" \
    /etc/kryezi-site-publisher.env
fi

echo "Installed MCP server and routing helper."
echo "Review /etc/kryezi-site-publisher.env before configuring tunnel-client."
