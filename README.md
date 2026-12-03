# FOYDALI AGENTLAR

Windows 11 uchun o‘zbek tilidagi AI agentlar markazi.

Maqsad — foydalanuvchiga kerakli ochiq manbali agentlarni bir joydan topish, tekshirish, o‘rnatish, sozlash, ishga tushirish va yangilash imkonini beruvchi yagona desktop dastur yaratish.

## Asosiy tamoyillar

- Dastur interfeysi, menyulari va yo‘riqnomalari o‘zbek tilida bo‘ladi.
- Agentlar katalogi va agentlarning o‘zi alohida saqlanadi.
- Tashqi loyihalarning kodini ruxsatsiz ko‘chirib olmaymiz; rasmiy GitHub manbasidan foydalanamiz.
- Har bir agent Windows mosligi, litsenziyasi, xavfsizligi, resurs talabi va yangilanish faolligi bo‘yicha tekshiriladi.
- O‘rnatishdan oldin foydalanuvchiga nimalar yuklanishi, qancha joy va qanday ruxsatlar kerakligi ko‘rsatiladi.
- API kalitlari va maxfiy ma’lumotlar repozitoriyga kiritilmaydi.
- Xavfli buyruqlar va tizimga ta’sir qiluvchi amallar foydalanuvchi tasdig‘isiz bajarilmaydi.

## Hozirgi bosqich

1. Agentlar katalogining boshlang‘ich ro‘yxatini tuzish.
2. Har bir manbaning litsenziyasi va Windows o‘rnatish talablarini tekshirish.
3. O‘rnatish va ishga tushirish mexanizmini loyihalash.
4. Windows desktop interfeysini yaratish.
5. Agentlarni alohida-alohida sinovdan o‘tkazish.

## Katalog

Boshlang‘ich agentlar ro‘yxati: [catalog/agents.json](catalog/agents.json)

Tanlash va xavfsizlik qoidalari: [docs/AGENT_TANLASH_QOIDALARI.md](docs/AGENT_TANLASH_QOIDALARI.md)


## Birinchi Windows MVP

Dastlabki ishchi qobiq qo‘shildi: Python/Tkinter boshqaruv oynasi, Ollama model ro‘yxatini tekshirish, win-agent backendini ishga tushirish/to‘xtatish va brauzer boshqaruv panelini ochish.

### Talablar

- Windows 10/11
- Python 3.10+
- Git for Windows
- Node.js 20.3+
- Ollama (lokal model bilan)

### O‘rnatish

PowerShell oynasida repozitoriy papkasidan:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
```

So‘ng dasturni ishga tushirish:

```powershell
.\scripts\start.ps1
```

Yoki:

```powershell
py -3 app\main.py
```

### Tashqi loyiha muallifligi\n\nBirinchi backend sinovi — [win-agent](https://github.com/zhoubingxuan/win-agent), muallif: **@zhoubingxuan**, litsenziya: **Apache-2.0**. Uning manba kodi alohida papkaga olinadi; bu repozitoriyga ko‘chirib qo‘yilmaydi.\n\n## Hozirgi MVP chegaralari

- win-agent alohida `D:\AI\Agents\win-agent` papkasiga olinadi; asl loyiha repozitoriyga ko‘chirib qo‘yilmaydi.
- Agentning ish papkasi `D:\AI\FoydaliAgentlar\workspace`, ma’lumotlari esa `D:\AI\FoydaliAgentlar\data`.
- Birinchi versiya win-agent boshqaruv panelini ochadi. Launcher o‘zbekcha, agent javoblari uchun o‘zbekcha ko‘rsatma sozlash skriptida qo‘shiladi; win-agent ichki paneli hozircha ingliz tilida. To‘liq panel tarjimasi keyingi vazifa.
- Bu MVP hali yakuniy EXE emas va kompyuterda amaliy sinovdan o‘tgan deb hisoblanmaydi.
- Avtomatik tasdiqlash yoqilmagan. Xavfli amallarni tasdiqlash mexanizmi agentning o‘zida ham saqlanadi.

## Muhim

Katalogdagi loyiha — o‘rnatishga tayyor yoki to‘liq sinovdan o‘tgan degani emas. Har bir agentning holati alohida belgilanadi. Dastur avval tekshiradi, keyin o‘rnatishga ruxsat beradi.

## Yagona Windows AI boshqaruvchisi

Oltita desktop agentdan olingan imkoniyatlar, qurilmaga mos arxitektura va bosqichma-bosqich reja:

- [Yagona Windows AI arxitekturasi](docs/YAGONA_WINDOWS_AI_ARXITEKTURASI.md)
- [Agentlar katalogi](catalog/agents.json)

Maqsad — kodlarni ko‘r-ko‘rona birlashtirish emas, balki bitta o‘zbekcha boshqaruv interfeysi, lokal model adapteri, xavfsiz vositalar va tasdiqlash tizimini yaratish. Birinchi sinov nomzodi — win-agent; Windows desktop boshqaruvi keyingi bosqichda POK-Agent/Pan-Agent bilan alohida baholanadi. Hech bir nomzod hozircha ushbu kompyuterda o‘rnatilgan yoki amaliy sinovdan o‘tgan deb hisoblanmaydi.
