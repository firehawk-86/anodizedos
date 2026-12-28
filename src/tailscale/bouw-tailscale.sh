#!/bin/bash
# bouw-tailscale.sh [OUT]: tailscaled and tailscale in one static program for the G5 -> uit/g5/tailscaled
# Left out: what a Power Mac has no use for (clouds, NAS brands, TPM), updating itself (our package does that) and sending logs to Tailscale.
cd "$(dirname "$0")" && . ./omgeving.sh; cd tailscale; V=$(cat VERSION.txt)
ZONDER=$($W/go-origineel/bin/go run ./cmd/featuretags --remove=appconnectors,aws,bird,capture,clientupdate,cloud,conn25,desktop_sessions,flashappliance,identityfederation,kube,logtail,netlog,relayserver,synology,systray,tap,tpm,wakeonlan) || exit 1
GOPPC64=power4 GOARCH=ppc64 CGO_ENABLED=0 nice -n 10 $W/go/bin/go build -trimpath -p 10 -tags purego,ts_include_cli,$ZONDER -ldflags "-s -w -X tailscale.com/version.longStamp=$V-anodizedos -X tailscale.com/version.shortStamp=$V" -o ${1:-$W/uit/g5/tailscaled} ./cmd/tailscaled
