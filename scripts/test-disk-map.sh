#!/bin/bash
set -euo pipefail
ca="$(brew --prefix)/etc/ca-certificates/cert.pem"
if [[ -s "$ca" ]]; then
  export SSL_CERT_FILE="${SSL_CERT_FILE:-$ca}"
  export BUNDLE_SSL_CA_CERT="${BUNDLE_SSL_CA_CERT:-$SSL_CERT_FILE}"
fi
exec brew test fancive/tap/disk-map
