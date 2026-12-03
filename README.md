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

1. GitHub’dagi rasmiy agent manbalarini katalogga kiritish.
2. Litsenziya, Windows mosligi, resurs talabi va xavfsizlikni tekshirish.
3. Har bir agent uchun alohida o‘rnatish yo‘riqnomasi va tekshiruv ro‘yxatini tayyorlash.
4. O‘rnatishdan oldin foydalanuvchiga yuklama va ruxsatlarni ko‘rsatadigan mexanizm yaratish.
5. Windows desktop interfeysini yaratish va agentlarni bittadan sinash.

## Katalogning hozirgi holati

- 38 ta loyiha katalogga kiritilgan.
- Ularning barchasi o‘rnatilmagan; Windows mosligi va resurs sarfi alohida sinovdan o‘tadi.
- `project_type` maydoni haqiqiy agentni, frameworkni, model muhitini va yordamchi vositani farqlaydi.

## JARVISga o‘xshash yordamchilar

- **Open.Jarvis** — Windows 10/11 uchun tayyor ish stoli yordamchisi nomzodi; xavfsizlik va amaliy sinov talab qiladi.
- **Leon** va **OpenVoiceOS** — ovozli shaxsiy yordamchi yo‘nalishi.
- **Khoj** — hujjatlar, xotira va internet izlashga yo‘naltirilgan yordamchi platforma.
- **Agent Zero** — ko‘p bosqichli vazifalarni bajaruvchi avtonom agent; yuqori ruxsat xavfi sababli alohida muhitda sinovdan o‘tadi.
- **Letta** va **Mem0** — agent xotirasi uchun qo‘shimcha platforma/komponentlar.
- **Skyvern** va **Stagehand** — brauzer ishlarini avtomatlashtirish vositalari.

Bu loyihalar tayyor yagona JARVIS dasturi degani emas. Ularning mos imkoniyatlari keyinchalik bitta o‘zbekcha Windows ilovasiga xavfsiz integratsiya qilish uchun baholanadi.

## Birinchi qo‘shilgan asosiy agent

- **Hermes Agent** — umumiy shaxsiy yordamchi. Rasmiy repozitoriyada native Windows o‘rnatish yo‘li ko‘rsatilgan. Hozircha katalogga kiritilgan, lekin noutbukga o‘rnatilmagan va amaliy sinovdan o‘tmagan.
- Rasmiy manba: https://github.com/NousResearch/hermes-agent
- O‘rnatish faqat alohida tekshiruv va foydalanuvchi tasdig‘idan keyin amalga oshiriladi.

## Katalog

Hozirgi katalogda **38 ta loyiha** bor: agentlar, agent frameworklari, mahalliy model muhiti va yordamchi media/hujjat vositalari. Ro‘yxat: [catalog/agents.json](catalog/agents.json)

Yangi qo‘shilgan loyihalar bo‘yicha qisqa saralash: [docs/KATALOG_SARALASH.md](docs/KATALOG_SARALASH.md)

Tanlash va xavfsizlik qoidalari: [docs/AGENT_TANLASH_QOIDALARI.md](docs/AGENT_TANLASH_QOIDALARI.md)


## Yagona Windows AI yordamchisi

Olti istiqbolli loyiha (win-agent, Thoth, Pan-Agent, POK-Agent, NOVA va Orbit) asosida bitta o‘zbekcha, lokal-first Windows yordamchisini yaratish rejasi: [Yagona Windows AI yordamchisi arxitekturasi](docs/YAGONA_WINDOWS_AI_YORDAMCHI_ARXITEKTURASI.md). Olti manba kodini ko‘r-ko‘rona birlashtirmaymiz; foydali arxitektura g‘oyalari alohida modullarda qayta ishlab chiqiladi. Dastlabki prototip HP Pavilion (Ryzen 7 7730U, 16 GB RAM, integratsiyalashgan Radeon) va Ollama uchun moslanadi.

## Muhim

Katalogdagi loyiha — o‘rnatishga tayyor yoki to‘liq sinovdan o‘tgan degani emas. Har bir agentning holati alohida belgilanadi. Dastur avval tekshiradi, keyin o‘rnatishga ruxsat beradi.
