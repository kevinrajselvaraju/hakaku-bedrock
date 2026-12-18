# HAK AKU deploy script (sandbox, ap-southeast-5). Uses short-lived SSO credentials only.
# Usage:  . <path>\creds.ps1 ; .\deploy.ps1 -Stage staging      then, once checked:  .\deploy.ps1 -Stage prod
#         -Stage staging (default) deploys stack hakaku-staging; -Stage prod deploys stack hakaku
#         -Streaming to turn on streamed answers
#         -AlertEmail you@example.com  alarm emails (never commit an address)
#         -NoWaf / -NoGuardrail        if the account does not allow them
param([ValidateSet("staging", "prod")][string]$Stage = "staging", [switch]$Streaming, [string]$AlertEmail, [switch]$NoWaf, [switch]$NoGuardrail)
$ErrorActionPreference = "Continue"   # native tools write progress to stderr; we check exit codes ourselves
$Region = "ap-southeast-5"
$Stack  = if ($Stage -eq "prod") { "hakaku" } else { "hakaku-staging" }
$Root   = Split-Path -Parent $MyInvocation.MyCommand.Path

function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $what (exit $LASTEXITCODE)"; exit 1 } }

$acct = (aws sts get-caller-identity --query Account --output text); Check "sts"
Write-Host "Account: $acct"
Write-Host "Stage: $Stage (stack $Stack)"
$Artifacts = "hakaku-artifacts-$acct-$Region"

aws s3api head-bucket --bucket $Artifacts *> $null
if ($LASTEXITCODE -ne 0) {
  aws s3api create-bucket --bucket $Artifacts --region $Region --create-bucket-configuration LocationConstraint=$Region | Out-Null; Check "create artifact bucket"
  aws s3api put-public-access-block --bucket $Artifacts --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true; Check "block public access"
}

aws cloudformation package --region $Region --template-file "$Root\infra\template.yaml" --s3-bucket $Artifacts --output-template-file "$Root\infra\packaged.yaml"; Check "package"
$Params = @(
  "EnableStreaming=$($Streaming.IsPresent.ToString().ToLower())",
  "EnableWaf=$((-not $NoWaf.IsPresent).ToString().ToLower())",
  "EnableGuardrail=$((-not $NoGuardrail.IsPresent).ToString().ToLower())",
  "DailyCallLimit=600"
)
# A redeploy keeps the values a stack already has, so the model is named each time.
$Params += "ModelId=global.anthropic.claude-haiku-5-5"
if ($AlertEmail) { $Params += "AlertEmail=$AlertEmail" }
elseif ($Stage -eq "prod") {
  # A redeploy keeps the address from the last deploy. A stack that never had one sends no alarm emails (checklist O1).
  Write-Host "WARNING: no -AlertEmail given. Alarm emails go only to the address from an earlier deploy; if there was none, nobody is warned."
}
function Deploy($extra) {
  aws cloudformation deploy --region $Region --template-file "$Root\infra\packaged.yaml" --stack-name $Stack --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND --no-fail-on-empty-changeset --parameter-overrides ($Params + $extra); Check "deploy"
}
function SiteUrl {
  aws cloudformation describe-stacks --region $Region --stack-name $Stack --query "Stacks[0].Outputs[?OutputKey=='SiteUrl'].OutputValue" --output text 2>$null
}
# CORS allows only the site's own address, which exists only after the first deploy.
$Origin = SiteUrl
if ($Origin -like "https://*") { Deploy @("AllowedOrigin=$Origin") }
else { Deploy @(); $Origin = SiteUrl; Check "site url"; Deploy @("AllowedOrigin=$Origin") }

$out = aws cloudformation describe-stacks --region $Region --stack-name $Stack --query "Stacks[0].Outputs" --output json | ConvertFrom-Json; Check "describe-stacks"
$o = @{}; $out | ForEach-Object { $o[$_.OutputKey] = $_.OutputValue }
# impact.html says "Counting started on <date>" until the first stats.json exists; the date is when this stack was first created.
$Started = (aws cloudformation describe-stacks --region $Region --stack-name $Stack --query "Stacks[0].CreationTime" --output text).Substring(0, 10); Check "stack creation time"
"window.HAKAKU_API = '$($o.ApiUrl)';`nwindow.HAKAKU_STREAM = '$($o.StreamUrl)';`nwindow.HAKAKU_STARTED = '$Started';" | Set-Content -Encoding ascii "$Root\frontend\config.js"

aws s3 sync "$Root\frontend" "s3://$($o.BucketName)" --region $Region --delete --exclude "stats.json" --cache-control "no-cache"; Check "s3 sync"
# Fonts never change under the same name: let browsers keep them.
aws s3 cp "$Root\frontend\assets\fonts" "s3://$($o.BucketName)/assets/fonts" --recursive --region $Region --cache-control "public, max-age=31536000, immutable"; Check "fonts cache"
# WhatsApp link previews need an absolute image URL, known only after deploy.
$index = [IO.File]::ReadAllText("$Root\frontend\index.html").Replace('content="assets/og-image.png"', "content=`"$($o.SiteUrl)/assets/og-image.png`"")
$tmp = Join-Path ([IO.Path]::GetTempPath()) "hakaku-index.html"
[IO.File]::WriteAllText($tmp, $index)
aws s3 cp $tmp "s3://$($o.BucketName)/index.html" --region $Region --content-type "text/html; charset=utf-8" --cache-control "no-cache"; Check "upload index"
# The sitemap needs this stack's own address too.
foreach ($f in @(@("sitemap.xml", "application/xml"), @("robots.txt", "text/plain"))) {
  $text = [IO.File]::ReadAllText("$Root\frontend\$($f[0])").Replace("https://d19uik703m3ers.cloudfront.net", $o.SiteUrl)
  $tmp = Join-Path ([IO.Path]::GetTempPath()) "hakaku-$($f[0])"
  [IO.File]::WriteAllText($tmp, $text)
  aws s3 cp $tmp "s3://$($o.BucketName)/$($f[0])" --region $Region --content-type $f[1] --cache-control "no-cache"; Check "upload $($f[0])"
}
# Run the stats function once so stats.json exists (it is excluded from the sync delete above, so later deploys keep it).
$StatsFn = aws cloudformation describe-stack-resource --region $Region --stack-name $Stack --logical-resource-id StatsFunction --query "StackResourceDetail.PhysicalResourceId" --output text
if ($LASTEXITCODE -eq 0 -and $StatsFn) {
  $StatsOut = Join-Path ([IO.Path]::GetTempPath()) "hakaku-stats-out.json"
  aws lambda invoke --region $Region --function-name $StatsFn $StatsOut | Out-Null
  if ($LASTEXITCODE -ne 0) { Write-Host "WARNING: the stats function did not run; impact.html shows the counting-started note until it does." }
} else { Write-Host "WARNING: no stats function found in stack $Stack." }
aws cloudfront create-invalidation --distribution-id $o.DistributionId --paths "/*" | Out-Null; Check "invalidation"
Write-Host "API : $($o.ApiUrl)"
Write-Host "SITE: $($o.SiteUrl)"

Write-Host "Smoke test..."
python "$Root\tools\smoke.py" $o.ApiUrl; Check "smoke test"
