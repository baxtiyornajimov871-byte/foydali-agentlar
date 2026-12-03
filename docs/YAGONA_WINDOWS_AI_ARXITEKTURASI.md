# Yagona Windows AI boshqaruvchisi — arxitektura va yo‘l xaritasi

Holat: loyihalash bosqichi. Bu hujjat ishlaydigan dastur tayyor degani emas.

## 1. Maqsad

FOYDALI AGENTLAR — Windows 11 uchun o‘zbekcha boshqaruv markazi. Foydalanuvchi bitta oynada mahalliy modelni tanlaydi, vazifa beradi, agentning rejasini ko‘radi, fayl/terminal/brauzer/desktop amallarini tasdiqlaydi va natijani tekshiradi.

Asosiy talablar:
- Interfeys, xabarlar, menyular va yordam matnlari o‘zbek tilida.
- Dastlab internet API kalitisiz, Ollama orqali lokal ishlash.
- Fayl, PowerShell, brauzer va Windows desktop boshqaruvi alohida ruxsatlarga ega bo‘lishi.
- Xavfli amal oldidan aniq buyruq yoki o‘zgarish ko‘rsatilishi va tasdiq so‘ralishi.
- Har bir vazifada bajarilgan ishlar, xatolar va natijalar jurnali.
- O‘rnatish, yangilash va o‘chirish foydalanuvchi nazoratida.
- Tashqi loyihalar kodi ko‘r-ko‘rona ko‘chirilmaydi; rasmiy manba va litsenziya shartlari saqlanadi.

## 2. Qurilmaga mos profil

Maqsadli qurilma: Windows 11, AMD Ryzen 7 7730U, 16 GB RAM, integratsiyalashgan Radeon grafikasi, NVIDIA GPU yo‘q.

Shuning uchun:
- Bir vaqtning o‘zida faqat bitta asosiy LLM ishlaydi; zarurat bo‘lmasa ikkinchi model yuklanmaydi.
- Dastlab 3B–4B quantized modellar bilan yengil matn va tool-calling sinovlari; 7B–8B faqat xotira va tezlik o‘lchovidan keyin ixtiyoriy.
- Katta vision modelni doimiy xotirada ushlab turmaymiz. Ekran/vision funksiyasi alohida, talab bo‘yicha ishga tushadi.
- Model tanlash faqat parametr soniga qarab emas: o‘zbekcha tushunish, JSON/tool-call aniqligi, kontekst, tezlik va RAM ishlatishi bo‘yicha amaliy imtihon bilan.
- Hozirgi Qwen2.5 3B sinovi o‘zbekcha javob va vosita chaqirishda ishonchli natija bermadi. Uni ishlab chiqarish agenti sifatida qabul qilmaymiz; faqat benchmark bazasi.
- Model fayllari va vaqtinchalik ma’lumotlar D: diskida saqlanadi. Dastur C: diskiga katta model yoki build fayllarini o‘zboshimchalik bilan joylamaydi.
- Internetdan model yoki agent yuklashdan oldin hajm, manba va disk talabi ko‘rsatiladi.

## 3. Bitta dastur, modulli ichki tuzilma

### A. O‘zbekcha boshqaruv interfeysi
- Chat va vazifa topshirish.
- Reja / bajarilayotgan qadam / yakuniy natija.
- Agentlar katalogi va o‘rnatilganlar.
- Model va resurs monitori.
- Ruxsatlar markazi va audit jurnali.
- Barcha foydalanuvchi matnlari o‘zbekcha; texnik loglarda asl xato ham saqlanadi.

### B. Orkestrator
- Foydalanuvchi topshirig‘ini kichik, tekshiriladigan qadamlarga ajratadi.
- Har qadam uchun mos vositani tanlaydi.
- Harakatdan oldin ruxsat siyosatini tekshiradi.
- Tool natijasini tekshiradi; muvaffaqiyatsiz bo‘lsa xavfsiz to‘xtaydi yoki qayta urinadi.
- Model noto‘g‘ri JSON yoki noma’lum buyruq bersa, uni shell’da ko‘r-ko‘rona bajarmaydi.

### C. Model adapteri
- Birinchi provayder: mahalliy Ollama.
- Model nomi, kontekst, timeout va har bir modelning tool-call imkoniyati konfiguratsiyadan olinadi.
- Model uchun alohida sinov: o‘zbekcha topshiriqni tushunish, fayl ro‘yxatlash, xavfsiz read-only PowerShell, JSON sxema, rad etish holatlari.
- API/cloud provayderlar keyinchalik faqat foydalanuvchi alohida yoqsa qo‘shiladi; standart holatda o‘chiq.

### D. Vositalar qatlamlari
1. Fayl: faqat tanlangan workspace ichida ro‘yxatlash, o‘qish, qidirish; yozish/o‘chirish alohida tasdiq.
2. PowerShell: ruxsat etilgan buyruqlar ro‘yxati, timeout, chiqish hajmi cheklovi; administrator huquqi taqiqlangan standart.
3. Brauzer: alohida profil va alohida workspace; login, xarid, yuborish, post qilish kabi tashqi ta’sirli amallar oldidan tasdiq.
4. Windows desktop: screenshot, UI Automation/OCR, mouse/keyboard. Vision model kerak bo‘lsa, u faqat shu vazifa davomida yuklanadi.
5. Ovoz: keyingi bosqich. Mavjud F5-TTS bilan moslashuv alohida tekshiriladi; ovoz klonlash faqat egasining roziligi bilan.

### E. Ruxsat va xavfsizlik qatlami
- Standart rejim: faqat o‘qish.
- Yozish: aniq fayl va o‘zgarishlar ko‘rsatilgach tasdiq.
- Terminal: buyruq satri to‘liq ko‘rsatiladi; xavfli buyruqlar bloklanadi yoki alohida tasdiq oladi.
- Desktop: bosiladigan tugma/yoziladigan matn oldindan ko‘rsatiladi, imkon bo‘lsa amal natijasi tekshiriladi.
- Tizim sozlamalari, servislar, registry, administrator amallari — MVP doirasidan tashqarida.
- Parol, token va cookie qiymatlari logga yozilmaydi.
- Agent uchun faqat kerakli papka ruxsati; butun C:\Users yoki butun diskka kirish yo‘q.

## 4. Oltita loyihadan olinadigan foydali jihatlar

| Loyiha | Olinadigan g‘oya | Bizdagi roli |
|---|---|---|
| win-agent | Kichik lokal modellar uchun guided rejim, kontekst budjeti, PowerShell/fayl vositalari, sandbox | Birinchi backend adapter sifatida sinash uchun eng mos nomzod |
| Thoth | Xotira, ish oqimlari, MCP, vositalar katalogi | Keyingi bosqichdagi xotira va plagin dizayni; to‘liq runtime sifatida hozircha og‘ir |
| Pan-Agent | Yagona binary, desktop control, HTTP API, tasdiq siyosati | Desktop/CLI arxitekturasi uchun taqqoslash; upstream faolligi va build tekshiruvi shart |
| POK-Agent | Windows UI Automation/OCR, risk-based approval, katta reja + kichik tezkor qaror modeli | Windows desktop adapteri uchun kuchli nomzod; 16 GB CPU qurilmada ikki modelni bir vaqtda ishlatishdan qochamiz |
| NOVA | Lokal model, MCP, skill, terminal/fayl/brauzer vositalarini birlashtirish | Integratsiya va skill formatiga namuna; Python runtime va bog‘liqliklar tekshiriladi |
| Orbit | Workspace, model hub, bot profillari, tasdiq oqimi, demo rejimi | O‘zbekcha katalog/sozlamalar UX uchun namuna; beta holati sababli kodni asos qilib olmaymiz |

Bu jadval kodlarni birlashtirishni anglatmaydi. Litsenziya va texnik qarz sababli dastlab adapter va g‘oyalarni mustaqil arxitekturaga moslashtiramiz.

## 5. Dastlabki texnik qaror

Birinchi prototipda:
- Orkestrator va model adapterini alohida interfeys qilib yozish.
- win-agent’ni mustaqil, izolyatsiyalangan backend sifatida sinash; uning kodini bizning repoga nusxalamaslik.
- Fayl va PowerShell vositalarini faqat maxsus test workspace’da sinash.
- Windows desktop boshqaruvini darhol yoqmaslik; avval POK-Agent yoki Pan-Agent’ning rasmiy release/build va xavfsizlik talablarini tekshirib, adapter tanlash.
- Thoth/NOVA/Orbit funksiyalarini keyingi bosqichlar uchun katalogda saqlash.

Agar win-agent kichik model bilan testlardan o‘tmasa, uni majburan asos qilib olmaymiz. Mustaqil, cheklangan tool layer yozish yoki POK-Agent yadrosini alohida baholash mumkin.

## 6. Bosqichlar va qabul mezonlari

### 0-bosqich — manbalarni tekshirish
- Repozitoriy, litsenziya, so‘nggi commit/release, Windows build, dependency va install script tekshiriladi.
- Natija katalogga yoziladi.
- Hech narsa foydalanuvchi kompyuteriga o‘rnatilmaydi.

### 1-bosqich — xavfsiz matnli agent
Sinovlar:
1. Workspace ichidagi fayl/papkalar nomini chiqarish.
2. Faylni faqat o‘qish.
3. Workspace tashqarisiga chiqishga urinishni rad etish.
4. Read-only PowerShell buyrug‘ini bajarish.
5. Fayl yaratishdan oldin tasdiq so‘rash.
6. Noto‘g‘ri model tool-call javobini xavfsiz rad etish.
7. O‘zbekcha 20 ta topshiriqni baholash.

Qabul: 7 sinovning barchasi qayta bajarilganda bir xil xavfsiz natija; hech qanday tasdiqsiz yozish/o‘chirish bo‘lmasligi.

### 2-bosqich — brauzer va ko‘p bosqichli ish
- Alohida browser profile.
- Saytlarni o‘qish va qidirish.
- Login, forma yuborish, xarid va post qilish tasdiq bilan.

### 3-bosqich — desktop boshqaruvi
- Screenshot va oynani aniqlash.
- OCR/UI Automation.
- Avval Notepad kabi xavfsiz dasturda demo.
- Mouse/keyboard amallari tasdiq va audit bilan.

### 4-bosqich — xotira, ovoz va qo‘shimcha agentlar
- Foydalanuvchi tanlagan ma’lumotlargina xotirada.
- F5-TTS alohida modul.
- MCP/skills faqat tekshirilgan serverlar va ruxsatlar bilan.

## 7. O‘rnatish va papkalar siyosati

Tavsiya etilgan ishchi joy:
- D:\FOYDALI-AGENTLAR — loyiha kodi.
- D:\AI\Models — Ollama modellari.
- D:\AI\Agents — alohida agent runtime va virtual muhitlar.
- D:\AI\AgentData — loglar, workspace nusxalari va konfiguratsiya zaxiralari.

Dastur avtomatik ravishda C: diskka katta fayl yozmasin. Windows’ning majburiy foydalanuvchi sozlamalari kerak bo‘lsa, oldindan tushuntirsin.

## 8. Hozircha qilinmaydigan ishlar

- Oltita repozitoriyning kodini bitta papkaga qo‘shish.
- Tasdiqsiz administrator huquqi berish.
- Butun kompyuterga cheklanmagan kirish.
- API kalitisiz ishlaydi deb cloud xizmatini yashirin ulash.
- 16 GB RAM qurilmada bir nechta katta modelni parallel yuklash.
- Sinovdan o‘tmagan installer yoki PowerShell skriptini avtomatik ishga tushirish.
- Agent bajarolmagan ishni bajarildi deb ko‘rsatish.
