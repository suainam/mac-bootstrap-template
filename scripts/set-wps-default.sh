#!/usr/bin/env bash
# Set WPS Office as the default handler for spreadsheet file types.
set -euo pipefail

DUTI="$(command -v duti || true)"
if [ -z "$DUTI" ]; then
  echo "duti not installed; run 'brew install duti' first" >&2
  exit 1
fi

WPS_BUNDLE_ID="com.kingsoft.wpsoffice.mac"
if ! mdfind "kMDItemCFBundleIdentifier == '$WPS_BUNDLE_ID'" | grep -q .; then
  echo "WPS Office not installed (bundle ID: $WPS_BUNDLE_ID)" >&2
  exit 1
fi

echo "Setting WPS Office as default for xlsx, csv, xls file types..."
"$DUTI" -s "$WPS_BUNDLE_ID" org.openxmlformats.spreadsheetml.sheet all
"$DUTI" -s "$WPS_BUNDLE_ID" public.comma-separated-values-text all
"$DUTI" -s "$WPS_BUNDLE_ID" com.microsoft.excel.xls all
echo "WPS Office is now the default spreadsheet application."
