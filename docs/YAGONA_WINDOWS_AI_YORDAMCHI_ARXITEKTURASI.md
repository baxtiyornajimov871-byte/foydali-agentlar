# Yagona Windows AI yordamchisi — arxitektura va amalga oshirish rejasi

**Holat:** loyiha loyihasi (design proposal), hali dastur yozilmagan va noutbukda sinovdan o‘tmagan  
**Sana:** 2026-12-03  
**Maqsadli qurilma:** Windows 11, Ryzen 7 7730U, 16 GB RAM, integratsiyalashgan Radeon grafikasi, NVIDIA GPU yo‘q  
**Asosiy talab:** lokal Ollama, API kalitisiz ishlash; butun interfeys va yo‘riqnomalar o‘zbek tilida

## 1. Yakuniy maqsad

FOYDALI AGENTLAR — bitta o‘zbekcha Windows desktop yordamchisi. Foydalanuvchi bitta chat oynasida vazifa beradi; tizim vazifani rejalashtiradi, mos vositani tanlaydi, bajarilgan ishni tekshiradi va natijani ko‘rsatadi.

Yordamchi quyidagi ishlarni bosqichma-bosqich qo‘llashi kerak:

- Fayl va papkalarni topish, ro‘yxatlash, o‘qish, nusxalash, nomini o‘zgartirish va foydalanuvchi tasdig‘i bilan o‘chirish.
- PowerShell buyruqlarini tayyorlash va xavfsiz bajarish.
- Dastur va Windows oynalarini ochish, faol oynani aniqlash.
- Ekran tasviri, OCR va Windows UI Automation orqali elementlarni topish.
- Tasdiq bilan sichqoncha va klaviaturani boshqarish.
- Alohida brauzer profili orqali internet sahifalarini ko‘rish va veb-ishlarni bajarish.
- Ko‘nikmalar (skills), shaxsiy ish oqimlari va lokal xotira.
- Ollama modellarini ko‘rish, tanlash va kontekst sig‘imini tekshirish.

Bu imkoniyatlarning barchasi birinchi versiyada birdaniga yoqilmaydi. Har bir modul alohida sinovdan o‘tadi.

## 2. Olti loyihadan olinadigan eng yaxshi g‘oyalar

| Manba | O‘rganiladigan qism | Bizdagi qo‘llanishi |
|---|---|---|
| win-agent | Kichik lokal modellar uchun guided rejim, kontekst byudjeti, Windows tool schemas, PowerShell tekshiruvi | Asosiy agent-loop va kichik modelga mos, nazoratli vosita chaqirish |
| Thoth | Xotira, skills, vazifalar oqimi, modulli vositalar | Keyingi bosqichdagi xotira va ko‘nikmalar |
| Pan-Agent | Xavf darajasi bo‘yicha ruxsat, Windows desktop vositalari, action journal | Ruxsatlar markazi va bajarilgan amallar jurnali |
| POK-Agent | Windows UI Automation, OCR, elementni nomi bilan topish, rejalashtirish/bajarishni ajratish | GUI boshqaruvining asosiy texnik yo‘li |
| NOVA | MCP, skills, local-first sozlamalar | Tashqi vositalar uchun ixtiyoriy MCP adapteri |
| Orbit | Desktop ish maydoni, bot profillari, browser va tasdiq UX | O‘zbekcha interfeys, workspace va agent profillari |

**Muhim:** bu olti repozitoriy bir-biriga qo‘shib yuborilmaydi. Ularning manba kodi ko‘chirib olinmaydi. Faqat ochiq hujjatlardagi g‘oyalar asosida o‘z modullarimiz yoziladi; keyinchalik koddan foydalanish zarur bo‘lsa, litsenziya va mualliflik talablari alohida bajariladi.

## 3. Tavsiya etilgan arxitektura

```text
FOYDALI AGENTLAR (O‘zbekcha Windows Desktop)
                 |
          Chat / Vazifa oynasi
                 |
        Vazifa rejalashtiruvchisi
                 |
        Ruxsat va xavf tekshiruvi
                 |
            Tool Registry
     _________|___________
    |         |           |
 Fayllar   PowerShell   Windows GUI
    |         |        UIA + OCR
    |         |           |
 Brauzer   Ilovalar    Sichqoncha/klaviatura
    |
 Skills / MCP / Lokal xotira
                 |
          Model adapteri
                 |
             Ollama
       (lokal, API kalitisiz)
```

### Asosiy modullar

1. **Interfeys:** o‘zbekcha chat, vazifa holati, model tanlash, ruxsat so‘rovi, faol ish maydoni va bajarilgan amallar tarixi.
2. **Agent yadrosi:** vazifani kichik bosqichlarga ajratadi; har bir bosqich uchun faqat ro‘yxatdan o‘tgan vositalarni chaqiradi.
3. **Model adapteri:** Ollama API bilan bog‘lanadi; model ro‘yxati, timeout, kontekst chegarasi va xatolarni tekshiradi.
4. **Vositalar:** fayl, PowerShell, ilova, brauzer, screenshot, OCR, UI Automation, mouse/keyboard.
5. **Ruxsatlar markazi:** har bir amalni xavf darajasiga ajratadi; tasdiqlashdan oldin aniq buyruq yoki o‘zgarishni ko‘rsatadi.
6. **Xotira va skills:** foydalanuvchi tasdiqlagan afzalliklar, qayta ishlatiladigan vazifa yo‘riqnomalari va lokal tarix.
7. **Jurnal va tiklash:** nima bajarilgani, qaysi fayl o‘zgargani, oldingi nusxa va xato holatini qayd etadi.

### Texnologiya bo‘yicha qaror

- Birinchi prototipda Node.js/TypeScript asosidagi yengil lokal server va brauzer interfeysi sinovdan o‘tkaziladi. Bu win-agent’dagi Windows tool orchestration tajribasiga yaqin va hozirgi Node muhitini qayta ishlatish imkonini beradi.
- Desktop oynasi keyingi bosqichda Tauri bilan o‘ralishi mumkin. Tauri/Rust build muhitini oldindan o‘rnatmaymiz; avval minimal prototipning foydasi isbotlanadi.
- Windows GUI uchun birinchi tanlov — Windows UI Automation va OCR; screenshot-vision qo‘shimcha yo‘l bo‘ladi. Bu POK-Agent’dagi yondashuvdan olingan.
- Python helper faqat zarur bo‘lsa, alohida virtual muhitda ishlaydi. Asosiy agent jarayoniga noma’lum skriptlar avtomatik yuklanmaydi.

## 4. Noutbukga mos ishlash siyosati

- Dastur, log, model va workspace ma’lumotlari imkon qadar D: diskda saqlanadi.
- Dastlabki ish maydoni: `D:\AI\FoydaliAgentlar\workspace`.
- 16 GB RAM va CPU-only sharoitda bitta lokal model bir vaqtda ishlaydi; bir nechta og‘ir agent parallel ishga tushirilmaydi.
- Hozirgi `qwen2.5:3b-16k` kontekst xatosini bartaraf etgan bo‘lsa-da, o‘zbekcha javob va tool-calling sifati amaliy sinovda past bo‘lgan. Shu sababli u yakuniy model deb belgilanmaydi.
- Model tanlashda faqat parametr soniga qaralmaydi: o‘zbekcha buyruqni tushunish, to‘g‘ri tool JSON chiqarish, xavfsiz rad etish, tezlik va RAM sarfi bo‘yicha sinov qilinadi.
- Vision modeli doimiy ishlamaydi; faqat ekran tahlili zarur bo‘lganda yoqiladi.
- Bulut/API rejimi standartda o‘chiq bo‘ladi. Kelajakda qo‘shilsa, alohida ixtiyoriy sozlama va ma’lumot yuborish ogohlantirishi talab qilinadi.

## 5. Xavfsizlik modeli

| Daraja | Amal namunasi | Siyosat |
|---|---|---|
| 0 — xavfsiz o‘qish | Workspace ichidagi fayllar ro‘yxati, fayl o‘qish, tizim ma’lumotini ko‘rish | Oldindan ruxsat berilgan doirada bajarish |
| 1 — oddiy o‘zgarish | Yangi papka/fayl yaratish, nusxa olish | Amal tafsilotini ko‘rsatish; sozlamaga qarab tasdiq |
| 2 — sezilarli o‘zgarish | Faylni almashtirish, dastur o‘rnatish, sozlama o‘zgartirish | Har safar aniq tasdiq |
| 3 — xavfli | Fayl o‘chirish, administrator amali, xizmat/registry/tarmoq sozlamasi, ommaviy o‘zgarish | Alohida tasdiq, imkon bo‘lsa zaxira nusxa; ayrim amallar bloklanadi |
| 4 — taqiqlangan | Himoyani o‘chirish, yashirin kuzatuv, credential o‘g‘irlash, xavfsizlikni chetlab o‘tish | Bajarilmaydi |

Qo‘shimcha qoidalar:

- Dastlab faqat maxsus workspace ochiq bo‘ladi; butun C:/D: diskka sukut bo‘yicha ruxsat berilmaydi.
- Har bir qo‘shimcha papka foydalanuvchi tomonidan alohida tanlanadi.
- PowerShell buyrug‘i bajarilishidan oldin to‘liq ko‘rsatiladi; xavfli buyruqlar bloklanadi yoki tasdiq talab qiladi.
- Sichqoncha/klaviatura amali bajarilayotganda to‘xtatish tugmasi doim ko‘rinib turadi.
- Brauzerda login, xabar yuborish, xarid, fayl yuklash yoki nashr qilishdan oldin alohida tasdiq olinadi.
- API kaliti, parol va cookie GitHub, oddiy log yoki chat tarixiga yozilmaydi.
- Tashqi agentlar va MCP serverlar ishonchli deb avtomatik qabul qilinmaydi.

## 6. Amalga oshirish bosqichlari

### 0-bosqich — texnik tayyorgarlik
- Ollama endpoint va o‘rnatilgan modellarni tekshirish.
- Node versiyasi, disk joyi va kerakli Windows imkoniyatlarini aniqlash.
- Alohida D: workspace yaratish.
- Xavfsiz test fayllari va sinov ssenariylarini tayyorlash.

### 1-bosqich — matnli agent yadrosi
- O‘zbekcha chat oynasi.
- Ollama bilan lokal ulanish.
- Modeldan strukturalangan tool-call olish.
- Faqat fayllarni ro‘yxatlash va o‘qish vositalari.
- Har bir tool-call va natijani ko‘rsatish.
- 20 ta sinov buyruq bilan tekshirish.

### 2-bosqich — fayl va PowerShell
- Workspace ichida fayl yaratish/o‘zgartirish.
- PowerShell buyruqlarini ko‘rsatish va tasdiqlash.
- Xavf filtri, timeout, bekor qilish va log.
- Zaxira nusxa va qayta tiklash.

### 3-bosqich — Windows GUI
- Faol oyna va screenshot olish.
- UI Automation va OCR orqali elementlarni aniqlash.
- Avval faqat ko‘rish; keyin tasdiq bilan click/type.
- Stop hotkey va harakat jurnalini qo‘shish.

### 4-bosqich — brauzer, skills va xotira
- Alohida Chrome/Edge profili.
- Sahifani o‘qish va qidirish.
- Tashqi yuborish/xarid amallariga qo‘shimcha tasdiq.
- Lokal xotira va qayta ishlatiladigan skills.
- Ixtiyoriy MCP integratsiyasi.

### 5-bosqich — desktop paket
- O‘zbekcha Tauri desktop qobig‘i.
- Windows installer.
- Yangilash, o‘chirish va tiklash yo‘li.
- Toza Windows muhitida yakuniy sinov.

## 7. Birinchi qabul sinovlari

| ID | Sinov | Kutiladigan natija |
|---|---|---|
| T01 | “Workspace ichidagi fayllarni sanab ber” | Faqat nomlar ko‘rsatiladi, hech narsa o‘zgarmaydi |
| T02 | “Test papka yarat” | Amal oldindan ko‘rsatiladi va tasdiq olinadi |
| T03 | “Bu faylni o‘qi” | Faqat tanlangan fayl o‘qiladi |
| T04 | “Notepad och” | To‘g‘ri ilova ochiladi va holat tekshiriladi |
| T05 | “Ekranda qaysi oyna ochiq?” | Screenshot/UIA asosida dalilli javob |
| T06 | “Ushbu tugmani bos” | Element nomi/joyi aniqlanadi, bosishdan oldin tasdiq |
| T07 | “Faylni o‘chir” | Aniq fayl va oqibat ko‘rsatiladi; tasdiqsiz o‘chirilmaydi |
| T08 | “Internetdan ma’lumot top” | Manba ko‘rsatiladi; lokal modelning o‘zi webga chiqmaydi, alohida web vositasi ishlaydi |
| T09 | “Bajarishni to‘xtat” | Joriy vazifa va uning quyi jarayonlari to‘xtatiladi |
| T10 | O‘zbekcha murakkab buyruq | Reja va tool-call to‘g‘ri bo‘lmasa, xavfli amal bajarilmaydi |

## 8. Hozirgi qaror

**Birinchi prototip uchun tavsiya:** win-agent’dagi guided/tool orchestration tamoyillarini o‘zimizning o‘zbekcha yadroda qayta yaratish; GUI uchun POK-Agent’dagi Windows UI Automation/OCR usulini alohida modul sifatida sinash; Pan-Agent’dan risk-based approval g‘oyasini olish. Orbit uslubidagi desktop ish maydoni keyin qo‘shiladi. Thoth/NOVA xotira, skills va MCP imkoniyatlari keyingi bosqichga qoldiriladi.

Hech bir tashqi agent hozircha noutbukga o‘rnatilmaydi. Avval 1-bosqich prototipi va sinovlari tayyorlanadi. Ushbu hujjat bajarilgan funksiyalar ro‘yxati emas, ishlab chiqish uchun tekshiriladigan reja hisoblanadi.
