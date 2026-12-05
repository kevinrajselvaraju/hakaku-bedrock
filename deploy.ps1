# HAK AKU deploy script (sandbox, ap-southeast-5). Uses short-lived SSO credentials only.
# Usage:  . <path>\creds.ps1 ; .\deploy.ps1          (add -Streaming to turn on streamed answers)
param([switch]$Streaming)
$ErrorActionPreference = "Continue"   # native tools write progress to stderr; we check exit codes ourselves
$Region = "ap-southeast-5"
$Stack  = "hakaku"
$Root   = Split-Path -Parent $MyInvocation.MyCommand.Path

function Check($what) { if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $what (exit $LASTEXITCODE)"; exit 1 } }

$acct = (aws sts get-caller-identity --query Account --output text); Check "sts"
Write-Host "Account: $acct"
$Artifacts = "hakaku-artifacts-$acct-$Region"

aws s3api head-bucket --bucket $Artifacts *> $null
if ($LASTEXITCODE -ne 0) {
  aws s3api create-bucket --bucket $Artifacts --region $Region --create-bucket-configuration LocationConstraint=$Region | Out-Null; Check "create artifact bucket"
  aws s3api put-public-access-block --bucket $Artifacts --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true; Check "block public access"
}

aws cloudformation package --region $Region --template-file "$Root\infra\template.yaml" --s3-bucket $Artifacts --output-template-file "$Root\infra\packaged.yaml"; Check "package"
aws cloudformation deploy --region $Region --template-file "$Root\infra\packaged.yaml" --stack-name $Stack --capabilities CAPABILITY_IAM CAPABILITY_AUTO_EXPAND --no-fail-on-empty-changeset --parameter-overrides EnableStreaming=$($Streaming.IsPresent.ToString().ToLower()); Check "deploy"

$out = aws cloudformation describe-stacks --region $Region --stack-name $Stack --query "Stacks[0].Outputs" --output json | ConvertFrom-Json; Check "describe-stacks"
$o = @{}; $out | ForEach-Object { $o[$_.OutputKey] = $_.OutputValue }
"window.HAKAKU_API = '$($o.ApiUrl)';`nwindow.HAKAKU_STREAM = '$($o.StreamUrl)';" | Set-Content -Encoding ascii "$Root\frontend\config.js"

aws s3 sync "$Root\frontend" "s3://$($o.BucketName)" --region $Region --delete --cache-control "no-cache"; Check "s3 sync"
# WhatsApp link previews need an absolute image URL, known only after deploy.
$index = [IO.File]::ReadAllText("$Root\frontend\index.html").Replace('content="assets/og-image.png"', "content=`"$($o.SiteUrl)/assets/og-image.png`"")
$tmp = Join-Path ([IO.Path]::GetTempPath()) "hakaku-index.html"
[IO.File]::WriteAllText($tmp, $index)
aws s3 cp $tmp "s3://$($o.BucketName)/index.html" --region $Region --content-type "text/html; charset=utf-8" --cache-control "no-cache"; Check "upload index"
aws cloudfront create-invalidation --distribution-id $o.DistributionId --paths "/*" | Out-Null; Check "invalidation"
Write-Host "API : $($o.ApiUrl)"
Write-Host "SITE: $($o.SiteUrl)"
