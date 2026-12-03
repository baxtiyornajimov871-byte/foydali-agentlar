$ErrorActionPreference = "Stop"

$Root = "D:\AI\Agents\upstream-src"
$Repositories = @(
    @{ Id = "thoth"; Url = "https://github.com/tokwalabs/Thoth.git" },
    @{ Id = "pan-agent"; Url = "https://github.com/Euraika-Labs/pan-agent.git" },
    @{ Id = "pok-agent"; Url = "https://github.com/Acekorneya/POK-Agent.git" },
    @{ Id = "nova-ai"; Url = "https://github.com/GoatSecurity/nova-ai.git" },
    @{ Id = "orbit-desktop"; Url = "https://github.com/aaka3h/orbit-desktop.git" }
)

Write-Host ""
Write-Host "FOYDALI AGENTLAR - upstream manbalarni tayyorlash"
Write-Host "Source papkasi: $Root"
Write-Host "Eslatma: bu bosqich faqat manba kodini yuklaydi. Dependency o'rnatilmaydi va kod ishga tushirilmaydi."
Write-Host ""

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git topilmadi. Git o'rnatilganini tekshiring."
}

New-Item -ItemType Directory -Path $Root -Force | Out-Null

foreach ($Repository in $Repositories) {
    $Target = Join-Path $Root $Repository.Id
    if (Test-Path (Join-Path $Target ".git")) {
        $CurrentUrl = (& git -C $Target remote get-url origin).Trim()
        if ($CurrentUrl -ne $Repository.Url) {
            throw "Papka boshqa Git manbasiga tegishli: $Target. Kutilgan: $($Repository.Url). Topildi: $CurrentUrl"
        }
        Write-Host "[BOR] $($Repository.Id) - origin tekshirildi"
        continue
    }

    if (Test-Path $Target) {
        throw "Git papkasi bo'lmagan mavjud papka bor, ustidan yozilmadi: $Target"
    }

    Write-Host "[YUKLANMOQDA] $($Repository.Id)"
    & git clone --depth 1 $Repository.Url $Target
    if ($LASTEXITCODE -ne 0) {
        throw "Git clone muvaffaqiyatsiz: $($Repository.Id)"
    }
    Write-Host "[TAYYOR] $($Repository.Id)"
}

Write-Host ""
Write-Host "Manba kodlari tayyorlandi."
Write-Host "Keyingi bosqich: Windows build, dependency, CLI/API va xavfsizlik adapterini tekshirish."
Write-Host "Hech bir agent avtomatik ishga tushirilmadi."
