#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://raw.githubusercontent.com/KhokhlovArtem/PublicShare/main"

sudo apt-get update
sudo DEBIAN_FRONTEND=noninteractive apt-get upgrade -y
sudo apt-get install -y ansible curl

tmp_dir="$(mktemp -d)"
trap 'rm -rf "$tmp_dir"' EXIT

curl -fsSL "$REPO_URL/healthcheck.yml" -o "$tmp_dir/healthcheck.yml"
ansible-playbook -i localhost, -c local \
  -e ansible_python_interpreter=/usr/bin/python3 \
  "$tmp_dir/healthcheck.yml"

if [ -f /var/run/reboot-required ]; then
  echo "Требуется перезагрузка. Перезагружаем сервер..."
  sudo reboot
else
  echo "Перезагрузка не требуется."
fi
