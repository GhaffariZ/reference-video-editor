<div dir="rtl">

# اسکیل جامع تدوین ویدیو بر اساس رفرنس (`reference-video-editor`)

**اسکیل چندایجنتی تدوین ویدیو (ریلز عمودی `9:16`، مصاحبه، تئاتر، مستند و تیزر مراسم `#ماجرا`) با افترافکت، پریمیر XML و مسترینگ صوتی FFmpeg**  
آنالیز کامل فریم‌به‌فریم و صوتی رفرنس · گیت تایید منابع قبل از ادیت · خط‌کش کادربندی افقی-به-عمودی `--xruler` · تبدیل میکروفون تک‌کاناله به مونو شفاف · حذف خودکار صحنه‌های تکراری · حفظ تغییرات دستی `.aep`

<div dir="ltr" align="left">

[English README](README.md) · [Releases](https://github.com/GhaffariZ/reference-video-editor/releases)

</div>

---

## تغییرات مهم در نسخه `v2.0.0`

در نسخه جدید، اسکیل از محدودیت تیزرهای مراسم خارج شده و با حفظ سبک‌های قبلی در قالب **پریست‌های آماده (`presets/`)**، یک جریان ۴ مرحله‌ای دقیق (**Reference-First**) پیاده‌سازی می‌کند:

1. **گیت ۱ — آنالیز کامل ویدیوی رفرنس یا توضیح ساختار (`analyze_reference.py`):**
   استخراج خودکار ابعاد، نسبت تصویر (`9:16` / `16:9` / `2.26:1`), نرخ فریم، زمان دقیق کات‌ها و مکث‌های سیاه (`#000000`)، میانگین طول پلان‌ها، رنج نوری/رنگی (`ref_frames_grid.jpg`)، و ساختار صوتی (`LUFS`، `BPM`، ضرب‌ها و افت انرژی).
2. **گیت ۲ — ارائه گزارش آنالیز و گرفتن ریسورس‌ها (توقف اجباری قبل از تدوین):**
   قبل از نوشتن تایم‌لاین، ساختار کشف‌شده به شما توضیح داده می‌شود و موارد کلیدی بررسی می‌شوند: لیست راش‌ها + **تعیین فایل مجاز مصاحبه‌شونده (و حذف مصاحبه‌های متفرقه)**، فایل صدا، مسیر موزیک/افکت صوتی، تایپوگرافی/لوگو، تغییرات دستی فایل `.aep` موجود، و انتخاب بین **رندر نهایی MP4** یا **تحویل پروژه آماده افترافکت**.
3. **گیت ۳ — کشف راش‌ها (`--xruler`)، مونو/شفاف‌سازی صدا و طرح بدون تکرار:**
   - تشخیص خودکار میکروفون‌های تک‌کاناله (`L-only`/`R-only` با اختلاف بیشتر از `18 dB`) و تبدیل به مونو دوکاناله مرکز با EQ شفاف‌سازی گفتار، برش روی مکث‌های `50ms RMS` و الزام شنیدن مستقیم با `read_file`.
   - جلوگیری از تکرار کلیپ‌های B-roll (`<= 1x` در کل ویدیو) و پوشاندن اسپلایس‌های صوتی زیر تصویر B-roll.
4. **گیت ۴ — ساخت یا پچ درجا در افترافکت و اسپات‌چک تک‌فریم:**
   پچ غیرمخرب فایل `.aep` باز/ذخیره‌شده (`AfterFX.exe -m -noui -r`)، اعمال کالرگرید دوگانه (`Lumetri` + `Color Balance 2` Split-Tone)، و بررسی بصری تک‌فریم‌ها با `aerender -s/-e` مطابق حالت تحویل درخواستی شما.

---

## نصب سریع روی همه ایجنت‌های هوش مصنوعی

<div dir="ltr">

```bash
# Universal install (Antigravity, Claude Code, Codex, Gemini CLI, Cursor, Windsurf, ...)
npx skills add GhaffariZ/reference-video-editor -g -y
```

```powershell
# PowerShell (removes legacy v1 editing-ceremony-teasers automatically)
git clone https://github.com/GhaffariZ/reference-video-editor.git
cd reference-video-editor
.\install.ps1 -Target all
```

```bash
# macOS / Linux
git clone https://github.com/GhaffariZ/reference-video-editor.git
cd reference-video-editor
./install.sh all
```

</div>

---

## اجرای مستقیم ابزارهای آنالیز پایتون

<div dir="ltr">

```bash
pip install -r requirements.txt
python skills/reference-video-editor/scripts/analyze_reference.py --video "ref.mp4" --out "./ref_audit"
python skills/reference-video-editor/scripts/inspect_rushes.py --root "./CLIP" --out "./rushes_audit" --xruler
```

</div>

</div>
