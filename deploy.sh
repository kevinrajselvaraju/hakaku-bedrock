#!/usr/bin/env bash
# HAK AKU deploy script for macOS and Linux. The same steps as deploy.ps1. Short-lived SSO credentials only.
# Usage:  ./deploy.sh --stage staging      then, once checked:  ./deploy.sh --stage prod
#         --stage staging (default) deploys stack hakaku-staging; --stage prod deploys stack hakaku
#         --streaming  --alert-email you@example.com  --no-waf  --no-guardrail
set -euo pipefail

STAGE=staging STREAMING=false ALERT_EMAIL= WAF=true GUARDRAIL=true
while [ $# -gt 0 ]; do
  case "$1" in
    --stage) STAGE="${2:-}"; shift ;;
    --streaming) STREAMING=true ;;
    --alert-email) ALERT_EMAIL="${2:-}"; shift ;;
    --no-waf) WAF=false ;;
    --no-guardrail) GUARDRAIL=false ;;
    *) echo "Unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
case "$STAGE" in
  prod) STACK=hakaku ;;
  staging) STACK=hakaku-staging ;;
  *) echo "--stage must be staging or prod" >&2; exit 2 ;;
esac

REGION=ap-southeast-5
ROOT="$(cd "$(dirname "$0")" && pwd)"
PYTHON="$(command -v python3 || command -v python)"
trap 'echo "FAILED at line $LINENO" >&2' ERR

ACCT="$(aws sts get-caller-identity --query Account --output text)"
echo "Account: $ACCT"
echo "Stage: $STAGE (stack $STACK)"
ARTIFACTS="hakaku-artifacts-$ACCT-$REGION"

if ! aws s3api head-bucket --bucket "$ARTIFACTS" >/dev/null 2>&1; then
  aws s3api create-bucket --bucket "$ARTIFACTS" --region "$REGION" --create-bucket-configuration LocationConstraint="$REGION" >/dev/null
  aws s3api put-public-access-block --bucket "$ARTIFACTS" --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
fi

aws cloudformation package --region "$REGION" --template-file "$ROOT/infra/template.yaml" --s3-bucket "$ARTIFACTS" --output-template-file "$ROOT/infra/packaged.yaml"

PARAMS=("EnableStreaming=$STREAMING" "EnableWaf=$WAF" "EnableGuardrail=$GUARDRAIL")
if [ -n "$ALERT_EMAIL" ]; then PARAMS+=("AlertEmail=$ALERT_EMAIL"); fi

deploy() {
  aws cloudformation deploy --region "$REGION" --template-file "$ROOT/infra/packaged.yaml" --stack-name "$STACK" \
    --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND --no-fail-on-empty-changeset --parameter-overrides "${PARAMS[@]}" "$@"
}
output() {
  aws cloudformation describe-stacks --region "$REGION" --stack-name "$STACK" \
    --query "Stacks[0].Outputs[?OutputKey=='$1'].OutputValue" --output text
}

# CORS allows only the site's own address, which exists only after the first deploy.
ORIGIN="$(output SiteUrl 2>/dev/null || true)"
case "$ORIGIN" in
  https://*) deploy "AllowedOrigin=$ORIGIN" ;;
  *) deploy; ORIGIN="$(output SiteUrl)"; deploy "AllowedOrigin=$ORIGIN" ;;
esac

API="$(output ApiUrl)"
SITE="$(output SiteUrl)"
BUCKET="$(output BucketName)"
DIST="$(output DistributionId)"
STREAM="$(output StreamUrl)"
if [ "$STREAM" = "None" ]; then STREAM=; fi

printf "window.HAKAKU_API = '%s';\nwindow.HAKAKU_STREAM = '%s';\n" "$API" "$STREAM" > "$ROOT/frontend/config.js"

# --delete would otherwise remove the file the daily function writes.
aws s3 sync "$ROOT/frontend" "s3://$BUCKET" --region "$REGION" --delete --exclude "stats.json" --cache-control "no-cache"
# WhatsApp link previews need an absolute image URL, known only after deploy.
TMP="$(mktemp)"
sed "s|content=\"assets/og-image.png\"|content=\"$SITE/assets/og-image.png\"|g" "$ROOT/frontend/index.html" > "$TMP"
aws s3 cp "$TMP" "s3://$BUCKET/index.html" --region "$REGION" --content-type "text/html; charset=utf-8" --cache-control "no-cache"
# The sitemap needs this stack's own address too.
for f in sitemap.xml:application/xml robots.txt:text/plain; do
  sed "s|https://d19uik703m3ers.cloudfront.net|$SITE|g" "$ROOT/frontend/${f%%:*}" > "$TMP"
  aws s3 cp "$TMP" "s3://$BUCKET/${f%%:*}" --region "$REGION" --content-type "${f#*:}" --cache-control "no-cache"
done
rm -f "$TMP"
aws cloudfront create-invalidation --distribution-id "$DIST" --paths "/*" >/dev/null
echo "API : $API"
echo "SITE: $SITE"
echo "Telegram bot setup (optional): docs/TELEGRAM.md"

echo "Smoke test..."
"$PYTHON" "$ROOT/tools/smoke.py" "$API"
