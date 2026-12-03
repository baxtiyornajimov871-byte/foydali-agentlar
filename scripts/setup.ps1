$ErrorActionPreference = "Stop"

$AgentPath = "D:\AI\Agents\win-agent"
$DataPath = "D:\AI\FoydaliAgentlar\data"
$WorkspacePath = "D:\AI\FoydaliAgentlar\workspace"
$Repository = "https://github.com/zhoubingxuan/win-agent.git"

Write-Host ""
Write-Host "FOYDALI AGENTLAR - dastlabki sozlash" -ForegroundColor Cyan
Write-Host "Agent papkasi: $AgentPath"
Write-Host ""

$Git = Get-Command git -ErrorAction SilentlyContinue
$Node = Get-Command node -ErrorAction SilentlyContinue
$Npm = Get-Command npm -ErrorAction SilentlyContinue

if (-not $Git) { throw "Git topilmadi. Git for Windows o'rnating." }
if (-not $Node -or -not $Npm) { throw "Node.js va npm topilmadi. Node.js 20.3 yoki yangiroq versiya kerak." }

$NodeVersionText = (& node --version).Trim().TrimStart("v")
$NodeVersion = [version]$NodeVersionText
if ($NodeVersion -lt [version]"20.3.0") {
    throw "Node.js 20.3+ kerak. Aniqlangan versiya: $NodeVersionText"
}

New-Item -ItemType Directory -Force -Path "D:\AI\Agents" | Out-Null
New-Item -ItemType Directory -Force -Path $DataPath | Out-Null
New-Item -ItemType Directory -Force -Path $WorkspacePath | Out-Null

if (Test-Path $AgentPath) {
    if (-not (Test-Path (Join-Path $AgentPath ".git"))) {
        throw "$AgentPath mavjud, lekin Git repozitoriy emas. Hech narsa o'zgartirilmadi."
    }
    $Remote = (& git -C $AgentPath remote get-url origin).Trim()
    if ($Remote -ne $Repository) {
        throw "Mavjud papka boshqa Git manbasiga tegishli. O'rnatish to'xtatildi: $Remote"
    }
    Write-Host "win-agent repozitoriysi mavjud. Mavjud fayllar saqlanadi." -ForegroundColor Yellow
} else {
    & git clone --depth 1 --branch main $Repository $AgentPath
    if ($LASTEXITCODE -ne 0) { throw "win-agent GitHub'dan yuklanmadi." }
}

$SettingsFile = Join-Path $AgentPath "src\settings.ts"
if (-not (Test-Path $SettingsFile)) {
    throw "win-agent ichida src\settings.ts topilmadi."
}
$SettingsText = [System.IO.File]::ReadAllText($SettingsFile)
$EnglishInstruction = 'en: "Always answer the user in English, even when the question is written in another language.",'
$UzbekInstruction = 'en: "Always answer the user in Uzbek using Latin script, even when the question is written in another language.",'
if ($SettingsText.Contains($EnglishInstruction)) {
    $SettingsText = $SettingsText.Replace($EnglishInstruction, $UzbekInstruction)
    [System.IO.File]::WriteAllText($SettingsFile, $SettingsText, (New-Object System.Text.UTF8Encoding($false)))
    Write-Host "Uzbek language instruction configured." -ForegroundColor Green
} elseif (-not $SettingsText.Contains($UzbekInstruction)) {
    throw "Language instruction format differs from expected upstream version. Manual review required."
}

Push-Location $AgentPath
try {
    Write-Host "Installing npm dependencies without lifecycle scripts..." -ForegroundColor Cyan
    & npm ci --ignore-scripts
    if ($LASTEXITCODE -ne 0) { throw "npm ci failed." }

    Write-Host "Building win-agent..." -ForegroundColor Cyan
    & npm run build
    if ($LASTEXITCODE -ne 0) { throw "win-agent build failed." }
}
finally {
    Pop-Location
}

Write-Host ""
Write-Host "Setup completed." -ForegroundColor Green
Write-Host "Next: python app\main.py"
Write-Host "Agent data: $DataPath"
Write-Host "Workspace: $WorkspacePath"
Write-Host "This step prepares the backend. Starting it is a separate step."
