# Обновляет About-описание и topics репозитория через GitHub API.
# Токен берётся у git credential manager и никогда не печатается.
$ErrorActionPreference = "Stop"
$repo = "sayomiyori/qwen4-35b-a3b-lab"

$description = @"
Qwen4-35B-A3B on 1x-3x RTX 3090 (no NVLink, BAR1 P2P): 691 tok/s 1-GPU & 735 tok/s TP3 single-stream decode, 3,426 tok/s @32 streams (262K ctx), 1M context on seal2 KV. Benchmarked across seppia, QEngine, Strata, llama.cpp, Maya & vLLM with raw logs and stdlib harness.
"@
$description = ($description -replace "\s+", " ").Trim()

$topics = @(
  "qwen4", "qwen4-35b-a3b", "moe", "mixture-of-experts",
  "rtx-3090", "rtx3090", "local-llm", "local-ai",
  "llm-inference", "inference-benchmark", "benchmarks",
  "seppia", "qengine", "strata", "llama-cpp", "vllm",
  "speculative-decoding", "dflash2", "long-context", "pcie-p2p", "quantization"
)

$cred = @("protocol=https", "host=github.com", "") | git credential fill
$token = ($cred | Where-Object { $_ -like "password=*" }).Substring(9)
if (-not $token) { throw "токен не найден в credential manager" }

$headers = @{
  Authorization          = "token $token"
  Accept                 = "application/vnd.github+json"
  "X-GitHub-Api-Version" = "2022-11-28"
}

Write-Host "=== PATCH description ==="
$body = @{ description = $description } | ConvertTo-Json -Compress
Invoke-RestMethod -Method Patch -Uri "https://api.github.com/repos/$repo" `
  -Headers $headers -Body $body -ContentType "application/json" | Out-Null

Write-Host "=== PUT topics ==="
$tbody = @{ names = $topics } | ConvertTo-Json -Compress
Invoke-RestMethod -Method Put -Uri "https://api.github.com/repos/$repo/topics" `
  -Headers $headers -Body $tbody -ContentType "application/json" | Out-Null

Write-Host "=== проверка ==="
$check = Invoke-RestMethod -Method Get -Uri "https://api.github.com/repos/$repo" -Headers $headers
"description: $($check.description)"
"длина: $($check.description.Length) символов"
"topics ($($check.topics.Count)): $($check.topics -join ', ')"
