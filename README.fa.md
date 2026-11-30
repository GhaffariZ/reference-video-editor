<div dir="rtl">

# اسکیل تدوین تیزرهای مراسم و هیئت (`editing-ceremony-teasers`)

**اسکیل استاندارد و چندایجنتی برای ساخت و اصلاح تیزرهای چنددوربینه مراسم، هیئت و رویدادها با سبک `#ماجرا`**  
حفظ خودکار تغییرات دستی افتر افکت · تحلیل سریع راش‌ها با Seek فریم کلیدی · برش دقیق صوت میکسر روی حفره‌های سکوت · همگام‌سازی موزیک سونو · ترنزیشن‌های نرم بزیر و اصلاح رنگ یکنواخت

<div dir="ltr" align="left">

[English README](README.md) · [Releases](https://github.com/GhaffariZ/editing-ceremony-teasers/releases)

</div>

---

## این اسکیل چه مشکلاتی را حل می‌کند؟

* **حفظ تغییرات دستی شما در افتر افکت باز:** قبل از هر تغییری، از فایل `.aep` بکاپ گرفته شده و تمام لایه‌ها و اسلایدرهای Lumetri از طریق یک نمونه موازی بدون پنجره (`AfterFX.exe -m -noui -r`) خوانده می‌شوند تا تغییرات دستی شما از بین نرود و با قفل فایل GUI تداخل ایجاد نشود.
* **اسکن سریع صدها راش و فایل‌های طولانی:** به جای دیکد کامل فایل‌های ۲۰ تا ۳۰ دقیقه‌ای، اسکریپت `inspect_rushes.py` با `PyAV seek` در چند ثانیه شیت‌های تصویری، میزان روشنایی (`y_mean`, `p5`, `p95`) و جهت حرکت دوربین (`Optical Flow`) را استخراج می‌کند.
* **برش تمیز مداحی و روضه بدون افتادن سر یا ته کلمات:** بعد از پیدا کردن حدود زمانی با `faster-whisper`، برش‌ها دقیقاً روی بازه‌های سکوت واقعی `RMS < 0.003` (بازه ۵۰ میلی‌ثانیه‌ای) قفل می‌شوند و حتماً با `read_file` گوش داده می‌شوند.
* **خداحافظی با ترنزیشن‌های تند و آزاردهنده چشم:** جایگزینی ویپ‌های `1920px` خطی و فلاش‌های کورکننده `+1.9 EV` با کات‌های ریتمیک (`~50%`)، دیزالوهای نرم (`~15%`)، گلایدهای بزیر محدود (`<= 110px` با بزرگنمایی ایمن `113%` بدون حاشیه سیاه) و مه نور گرم حداکثر `+0.42 EV`.
* **میکس موزیک سونو و ساند افکت‌های واقعی:** چینش دقیق نقاط اوج موزیک سونو با کراس‌فید کسینوسی، داکینگ نرم زیر صدای مداح/سخنران و استفاده محدود و به‌جا از افکت‌های صوتی (بدون شلوغ‌کاری صوتی روی کات‌های ساده).

---

## نصب سریع برای همه ایجنت‌های هوش مصنوعی

این مخزن مطابق استاندارد باز **[Agent Skills](https://agentskills.io)** طراحی شده و در همه ابزارهای مطرح پشتیبانی می‌شود:

### روش ۱: نصب همگانی با یک دستور (`npx skills`)
برای **Antigravity، Claude Code، Codex، Gemini CLI، Cursor، Windsurf، Copilot و...**:

<div dir="ltr">

```bash
npx skills add GhaffariZ/editing-ceremony-teasers -g -y
```

</div>

### روش ۲: نصب با اسکریپت محلی (بدون نیاز به Node.js)

**در ویندوز (PowerShell):**
<div dir="ltr">

```powershell
git clone https://github.com/GhaffariZ/editing-ceremony-teasers.git
cd editing-ceremony-teasers
.\install.ps1 -Target all
```

</div>

*(می‌توانید به جای `all` یکی از مقادیر `antigravity`، `claude`، `codex`، `gemini`، `cursor`، `windsurf` یا `project` را بدهید.)*

**در مک یا لینوکس:**
<div dir="ltr">

```bash
git clone https://github.com/GhaffariZ/editing-ceremony-teasers.git
cd editing-ceremony-teasers
./install.sh all
```

</div>

### روش ۳: نصب مستقیم به عنوان پلاگین در کلاد کد و جمینای
* **Claude Code:**
  <div dir="ltr">

  ```text
  /plugin marketplace add GhaffariZ/editing-ceremony-teasers
  /plugin install editing-ceremony-teasers@ghaffariz-skills
  ```

  </div>
* **Gemini CLI:**
  <div dir="ltr">

  ```bash
  gemini extensions install https://github.com/GhaffariZ/editing-ceremony-teasers
  ```

  </div>

---

## پیش‌نیازهای پایتون (برای اجرای اسکریپت تحلیل راش‌ها)

<div dir="ltr">

```bash
pip install -r requirements.txt
python skills/editing-ceremony-teasers/scripts/inspect_rushes.py --root "E:\Ceremony_Rushes" --out ".\rushes_catalog"
```

</div>

---

## نحوه فراخوانی در مکالمه

پس از نصب، در هر ایجنتی کافی است مسیر راش‌ها، صوت جلسه و موزیک زمینه را بدهید؛ مثلاً:

> *«با استفاده از اسکیل `editing-ceremony-teasers` راش‌های مسیر `E:\Ceremony` و صوت میکسر `ZOOM` را آنالیز کن، تغییرات رنگی قبلی داخل `Teaser.aep` را حفظ کن، تصاویر مداح دوم را اضافه کن، ترنزیشن‌ها را نرم و روان بساز و خروجی نهایی 1080p رندر بگیر.»*

---

## سازنده و مجوز

توسعه‌یافته توسط **Ghaffari** ([GhaffariZ](https://github.com/GhaffariZ)) — منتشرشده تحت مجوز **MIT**.

</div>
