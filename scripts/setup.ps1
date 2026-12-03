$ErrorActionPreference = "Stop"

$AgentPath = "D:\AI\Agents\win-agent"
$DataPath = "D:\AI\FoydaliAgentlar\data"
$WorkspacePath = "D:\AI\FoydaliAgentlar\workspace"
$Repository = "https://github.com/zhoubingxuan/win-agent.git"

Write-Host ""
Write-Host "FOYDALI AGENTLAR — dastlabki sozlash" -ForegroundColor Cyan
Write-Host "Agent alohida papkaga o'rnatiladi: $AgentPath"
Write-Host ""

$Git = Get-Command git -ErrorAction SilentlyContinue
$Node = Get-Command node -ErrorAction SilentlyContinue
$Npm = Get-Command npm -ErrorAction SilentlyContinue

if (-not $Git) { throw "Git topilmadi. Git for Windows o'rnating va qayta urinib ko'ring." }
if (-not $Node -or -not $Npm) { throw "Node.js/npm topilmadi. Node.js 20.3 yoki yangiroq versiya o'rnating." }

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
        throw "$AgentPath mavjud, lekin Git repozitoriy emas. Hech narsa o'zgartirilmadi. Papkani avval tekshiring."
    }
    $Remote = (& git -C $AgentPath remote get-url origin).Trim()
    if ($Remote -ne $Repository) {
        throw "$AgentPath boshqa Git manbasiga tegishli. Xavfsizlik uchun o'rnatish to'xtatildi: $Remote"
    }
    Write-Host "win-agent repozitoriysi allaqachon mavjud. Mavjud fayllar ustidan yozilmadi." -ForegroundColor Yellow
} else {
    & git clone --depth 1 --branch main $Repository $AgentPath
    if ($LASTEXITCODE -ne 0) { throw "win-agent GitHub'dan yuklanmadi." }
}

# Win-agent hozircha UI tilida faqat en/zh variantlarini beradi.
# Shu sababli agent javoblari uchun inglizcha yo'riqnoma o'zbekcha ko'rsatmaga almashtiriladi.
$SettingsFile = Join-Path $AgentPath "src\settings.ts"
$SettingsText = [System.IO.File]::ReadAllText($SettingsFile)
$EnglishInstruction = 'en: "Always answer the user in English, even when the question is written in another language.",'
$UzbekInstruction = 'en: "Always answer the user in Uzbek using Latin script, even when the question is written in another language.",'
if ($SettingsText.Contains($EnglishInstruction)) {
    $SettingsText = $SettingsText.Replace($EnglishInstruction, $UzbekInstruction)
    [System.IO.File]::WriteAllText($SettingsFile, $SettingsText, [System.Text.UTF8Encoding]::new($false))
    Write-Host "Agent javoblari uchun o'zbekcha ko'rsatma qo'shildi." -ForegroundColor Green
} elseif (-not $SettingsText.Contains($UzbekInstruction)) {
    throw "win-agent til ko'rsatmasi kutilgan formatda emas. Qo'lda tekshirish kerak."
}

Push-Location $AgentPath
try {
    Write-Host "NPM bog'liqliklari xavfsiz rejimda o'rnatilmoqda..." -ForegroundColor Cyan
    & npm ci --ignore-scripts
    if ($LASTEXITCODE -ne 0) { throw "npm ci muvaffaqiyatsiz tugadi." }

    Write-Host "TypeScript loyihasi yig'ilmoqda..." -ForegroundColor Cyan
    & npm run build
    if ($LASTEXITCODE -ne 0) { throw "win-agent build muvaffaqiyatsiz tugadi." }
}
finally {
    Pop-Location
}

Write-Host ""
Write-Host "Sozlash tugadi." -ForegroundColor Green
Write-Host "Keyingi qadam: python app\main.py"
Write-Host "Agent ma'lumotlari: $DataPath"
Write-Host "Ish papkasi: $WorkspacePath"
Write-Host "Eslatma: bu bosqich faqat win-agent backendini tayyorlaydi; kompyuterda ishga tushirish alohida bajariladi."
