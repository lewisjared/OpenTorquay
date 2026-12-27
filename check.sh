#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m unittest -v
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp eglo-listener.yaml "$tmp/"
cat > "$tmp/secrets.yaml" <<EOF2
wifi_ssid: test-only
wifi_password: dummy-password
eglo_api_key: "$(openssl rand -base64 32)"
eglo_ota_password: dummy-ota
EOF2
cp off-test.yaml "$tmp/"
printf "\neglo_a_off: 0x123401\neglo_b_off: 0x567801\n" >> "$tmp/secrets.yaml"
printf "\npackages:\n  test: !include off-test.yaml\n" >> "$tmp/eglo-listener.yaml"
uvx esphome@2026.12.2 compile --only-generate "$tmp/eglo-listener.yaml"
cp light-room.yaml torquay.h eglo-bridge.yaml bridge.yaml room.yaml "$tmp/"
printf "\neglo_a_prefix: '0x1234'\neglo_b_prefix: '0x5678'\n" >> "$tmp/secrets.yaml"
uvx esphome@2026.12.2 compile --only-generate "$tmp/eglo-bridge.yaml"

cp eglo-b1.yaml "$tmp/"
uvx esphome@2026.12.2 compile --only-generate "$tmp/eglo-b1.yaml"

cp eglo-b6.yaml "$tmp/"
uvx esphome@2026.12.2 compile --only-generate "$tmp/eglo-b6.yaml"

cp eglo-b8.yaml "$tmp/"
uvx esphome@2026.12.2 compile --only-generate "$tmp/eglo-b8.yaml"
