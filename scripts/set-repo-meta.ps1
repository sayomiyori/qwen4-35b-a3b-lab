# Обновляет About-описание, homepage и 20 topics репозитория через GitHub API.
# Токен берётся у git credential manager и никогда не печатается.
$ErrorActionPreference = "Stop"
$repo = "sayomiyori/qwen4-35b-a3b-lab"
$homepage = "https://sayomiyori.github.io/rtx3090-llm-benchmarks/"

$description = @"
Qwen4-35B-A3B on 1x-3x RTX 3090 (BAR1 P2P 52.1 GB/s, no NVLink): 691 tok/s 1-GPU & 916 tok/s TP3 solo, 1,330 @8 1-GPU & 4,729 tok/s @48 stock (262K), 94.5% HumanEval (41s), 10.4K prefill, 1M seal2 KV across 8 engines (seppia, QEngine, qwen4_fast, Strata, llamAmpere, llama.cpp, Maya, vLLM).
"@
$description = ($description -replace "\s+", " ").Trim()
if ($description.Length -gt 350) { throw "description exceeds 350 chars: $($description.Length)" }

# Strictly <= 20 lowercase topics (GitHub API limit)
$topics = @(
  "qwen4", "qwen4-35b-a3b", "moe", "mixture-of-experts",
  "rtx-3090", "rtx3090", "local-llm", "llm-inference",
  "inference-benchmark", "benchmarks", "seppia", "qengine",
  "qwen4-fast", "llamampere", "strata", "llama-cpp",
  "vllm", "speculative-decoding", "dflash2", "pcie-p2p"
)
if ($topics.Count -gt 20) { throw "topics exceed 20: $($topics.Count)" }

$cred = @("protocol=https", "host=github.com", "") | git credential fill
$token = ($cred | Where-Object { $_ -like "password=*" }).Substring(9)
if (-not $token) { throw "токен не найден в credential manager" }

$headers = @{
  Authorization          = "token $token"
  Accept                 = "application/vnd.github+json"
  "X-GitHub-Api-Version" = "2022-11-28"
}

Write-Host "=== PATCH description & homepage ==="
$body = @{ description = $description; homepage = $homepage } | ConvertTo-Json -Compress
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
"homepage: $($check.homepage)"
"topics ($($check.topics.Count)): $($check.topics -join ', ')"
