# Usage: $env:B3TA_KEY = "..."; ./b3ta-upload.ps1 FILE [FILE...]
param([Parameter(Mandatory, ValueFromRemainingArguments)][string[]]$Files)
if (-not $env:B3TA_KEY) { throw "Set `$env:B3TA_KEY first." }
foreach ($f in $Files) {
  $name = [uri]::EscapeDataString((Split-Path $f -Leaf))
  $r = Invoke-RestMethod -Method Post -Uri "https://b3ta.lol/api/files/upload?name=$name" -InFile $f -ContentType "application/octet-stream" -Headers @{ Authorization = "Bearer $env:B3TA_KEY" }
  $r.url
}
