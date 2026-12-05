# Free Tools — Installation / دليل التثبيت

> **Release status:** The source-code archive has not yet been uploaded to this repository. Installation commands below are for the complete release, once published.

> **حالة الإصدار:** لم تُرفع ملفات الشيفرة الكاملة بعد. الأوامر التالية مخصصة للنسخة الكاملة بعد نشرها.

Free Tools is a self-hosted collection of **553 browser-based tools** in **12 languages** and **13 categories**. It requires **Python 3.10+**. Docker is optional.

## macOS / Linux

```bash
git clone https://github.com/in3ctor/Free-tools.git
cd Free-tools
sh install.sh
```

## Windows

Download **Code → Download ZIP**, extract it, then run `install.cmd` (Python 3.10+ required). Alternatively, use PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

## Customization / التخصيص

The full installer prompts for a **site name, domain, logo, favicon, colour palette (including pistachio), language, selected tools, contact details, port, and hosting method**.

عند نشر الملفات الكاملة، يسألك برنامج التثبيت عن **اسم الموقع والدومين والشعار وأيقونة المتصفح والألوان (ومنها الفستقي) واللغة والأدوات والمنفذ وطريقة التشغيل**.

To customize later, run `python3 in3ctor.py customize`, or build with `python3 in3ctor.py build`. The generated static site lives in `dist/`.

## Licences

Original project code: MIT. Bundled third-party packages have separate licences, including ffmpeg WebAssembly under GPL-2.0-or-later. Read the full licence and third-party notices once the source archive is published.
