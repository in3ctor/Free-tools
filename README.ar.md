<div dir="rtl">

# in3ctor — منصة أدوات تعمل داخل المتصفح وتستضيفها بنفسك

**553 أداة مجانية بـ12 لغة، تعمل كلها داخل متصفح الزائر.** ضغط الصور، دمج ملفات PDF، إنشاء رموز QR، تحويل الوحدات، تنسيق JSON، قص الصوت وغيرها الكثير، والملفات لا تغادر جهاز المستخدم.

in3ctor مولّد مواقع ثابتة: يحوّل مكتبة "محرّكات" الأدوات إلى آلاف الصفحات السريعة والمهيأة لمحركات البحث (صفحة لكل أداة بكل لغة). ثبّته على سيرفرك، وضع اسمك وشعارك وألوانك، فيصير عندك موقع أدوات خاص بك.

[English](README.md)

---

## المزايا

- **553 أداة في 13 قسماً**: QR، الصور، PDF، النصوص، المطورين، المحوّلات، الحاسبات، الأمان، التصميم، الصوت والفيديو، أدوات يومية، السوشال ميديا، اللغات.
- **الخصوصية أولاً**: الأدوات تعمل في المتصفح (JavaScript وWebAssembly). لا رفع ملفات، ولا حسابات، ولا تتبع، ولا خطوط خارجية.
- **12 لغة** مع دعم الاتجاه من اليمين لليسار.
- **هويتك أنت**: الاسم والشعار والأيقونة والألوان والخطوط واللغة الافتراضية والفوتر والروابط ونص "من نحن"، كلها من ملف إعدادات واحد.
- **SEO جاهز**: روابط canonical وhreflang وsitemap وrobots.txt وصورة مشاركة وبيانات منظمة.
- **وضع فاتح وداكن**، وقائمة جانبية قابلة للطي، وقائمة للجوال.
- **مخرجات ثابتة**: مجلد `dist/` يُرفع على أي استضافة.

## التثبيت السريع

تحتاج **Python 3.10 أو أحدث**. مكتبة Pillow اختيارية (تضيف أيقونات PNG وصورة المشاركة).

```bash
git clone https://github.com/YOUR-NAME/in3ctor.git
cd in3ctor
./install.sh                 # لينكس / ماك
```

على ويندوز: افتح `install.cmd` بنقرتين.

المثبّت يسألك عن: اسم الموقع، الدومين، مسار الشعار، مسار أيقونة المتصفح، الألوان (مجموعة جاهزة أو 5 ألوان hex)، اللغة الافتراضية، الأدوات (`all` أو أقسام مثل `pdf,images,qr`)، البريد ورابط الدعم (اختياري)، المنفذ، وطريقة التشغيل. لكل سؤال قيمة افتراضية تظهر بين قوسين، ويتحقق المثبّت من صحة كل إجابة.

بعدها يحفظ الإعدادات، ويثبّت Pillow إذا وافقت، ويبني الموقع ويشغّله.

## طرق التشغيل

| الطريقة | مناسبة لـ | ماذا يحدث |
|---|---|---|
| `local` | التجربة، ماك، ويندوز | خادم Python المدمج: `python3 in3ctor.py serve` |
| `compose` | السيرفرات (موصى بها) | `docker compose up -d --build` مع nginx داخل الحاوية |
| `docker` | سيرفر بدون Compose | `docker build` ثم `docker run` |
| `linux-nginx` | سيرفر لينكس عليه nginx | ينسخ الموقع إلى `/var/www/<الاسم>` ويضيف إعداد nginx |
| `linux-service` | سيرفر لينكس صغير بدون nginx | خدمة systemd تشغّل الخادم المدمج |

### Docker Compose

```bash
cp config/site.example.json config/site.json    # عدّله، أو شغّل: python3 in3ctor.py setup
docker compose up -d --build
```

الموقع على `http://localhost:8080` (غيّر `PORT` في ملف `.env`). مجلد `config/` مربوط بالحاوية، والحاوية تعيد البناء عند التشغيل فقط إذا تغيّرت إعداداتك.

### لينكس مع nginx

```bash
sudo apt install python3 python3-pil nginx git
git clone https://github.com/YOUR-NAME/in3ctor.git && cd in3ctor
python3 in3ctor.py setup          # اختر linux-nginx
sudo certbot --nginx -d tools.example.com   # لتفعيل HTTPS
```

## التخصيص بدون إعادة تثبيت

```bash
python3 in3ctor.py customize                     # نفس الأسئلة مع إجاباتك الحالية كقيم افتراضية
python3 in3ctor.py customize --set site.name="أدواتي" colors.primary="#225588"
python3 in3ctor.py customize --set brand.logo=~/logo-new.png
```

كل الإعدادات في **`config/site.json`**، وأي إعداد غير موجود يُؤخذ من `defaults.json`. كل الخيارات موضحة في [`config/site.example.json`](config/site.example.json) وفي جدول ملف README الإنجليزي.

## التحديث

```bash
python3 in3ctor.py update
```

الأمر يأخذ نسخة احتياطية من `config/` إلى `backups/`، ثم يسحب آخر إصدار (`git pull --ff-only`)، ويعيد البناء ويحدّث الموقع الشغّال. إعداداتك وشعارك وألوانك محفوظة لأن **مجلد `config/` غير متتبَّع في git**، ومربوط كـvolume في Docker.

إذا نزّلت المشروع كملف ZIP بدل git: نزّل الإصدار الجديد، وانسخ مجلد `config/` القديم إليه، ثم شغّل `python3 in3ctor.py build`.

## الأوامر

| الأمر | الوظيفة |
|---|---|
| `python3 in3ctor.py setup` | المثبّت التفاعلي (`--answers file.json --yes` للتثبيت الآلي) |
| `python3 in3ctor.py customize` | تغيير الإعدادات وإعادة البناء |
| `python3 in3ctor.py build` | بناء مجلد `dist/` |
| `python3 in3ctor.py serve` | تشغيل الموقع محلياً |
| `python3 in3ctor.py update` | التحديث مع الحفاظ على الإعدادات |
| `python3 in3ctor.py doctor` | فحص المتطلبات والإعدادات |

## الخصوصية

الأدوات تعمل بدون إنترنت بعد تحميل الصفحة. بعض الأدوات تحتاج الشبكة بطبيعتها وتوضح ذلك في صفحتها (مثل أداة صور يوتيوب المصغرة). الموقع لا يحمّل أي تحليلات أو إعلانات أو خطوط خارجية إلا إذا فعّلت `fonts.google_css2` أو `contact.bmc_widget_id`.

## الترخيص

كود in3ctor مرخص بـ[MIT](LICENSE). المكتبات الخارجية المضمّنة تحتفظ بتراخيصها، وأهمها أن نواة ffmpeg (WebAssembly) المستخدمة في أدوات الصوت والفيديو مرخصة بـ**GPL-2.0 أو أحدث**. التفاصيل في [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

</div>
