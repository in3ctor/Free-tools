# -*- coding: utf-8 -*-
"""Catalog: categories, shared UI strings, page families and the list of all tool pages (English source text)."""

CATS = [
  ('qr',       '🔳', 'QR Code', 'Create and scan QR codes for links, Wi-Fi, WhatsApp, contacts and more. Free, permanent, no sign-up.'),
  ('images',   '🖼️', 'Image', 'Compress, convert, resize, crop and edit images right in your browser.'),
  ('pdf',      '📄', 'PDF', 'Merge, split, rotate, convert and edit PDF files without uploading them.'),
  ('text',     '✍️', 'Text', 'Count, clean, convert, compare and transform text.'),
  ('dev',      '💻', 'Developer', 'Formatters, encoders, converters and generators for developers.'),
  ('convert',  '📏', 'Converters', 'Unit, number, date and time converters.'),
  ('calc',     '🧮', 'Calculators', 'Math, finance, health and everyday calculators.'),
  ('security', '🔐', 'Security', 'Passwords, hashes, encryption and privacy tools.'),
  ('design',   '🎨', 'Design', 'Colors, gradients, shadows and CSS generators.'),
  ('media',    '🎬', 'Audio & Video', 'Record, convert, trim and edit audio and video files.'),
  ('utilities','🧰', 'Utilities', 'QR codes, barcodes, timers and handy everyday tools.'),
  ('social',   '📣', 'Social Media', 'Fancy text, link generators and social media helpers.'),
  ('language', '🌍', 'Language', 'Arabic, Persian and multilingual text tools.'),
]

# Shared UI strings (keys become ui.<key>)
UI = {
  'all_tools': 'All tools', 'all': 'All', 'about': 'About & privacy', 'support': 'Buy me a coffee',
  'footer': '{n} free tools that run in your browser. Your files never leave your device.',
  'title_tool': '{name} — Free Online, No Upload | {site}',
  'home_title': '{site} — {n} Free Online Tools, No Upload, No Sign-up',
  'home_desc': '{n} free online tools for images, PDF, text, video, audio, developers and more. Everything runs in your browser: no uploads, no account.',
  'hero_h1': '{n} free tools<br>that run in your browser',
  'hero_p': 'Images, PDF, text, audio, video, developer tools and calculators. No sign-up, no watermark, and your files never leave your device.',
  'badge_private': 'No uploads', 'badge_free': 'Free & fast', 'badge_noacc': 'No account', 'badge_offline': 'Works offline',
  'search_ph': 'Search {n} tools… (e.g. compress, PDF, QR)',
  'search_ph2': 'Search tools… (e.g. compress, PDF, QR)',
  'hero_h1b': 'Free tools that run in your browser',
  'uni_title': 'Drop any file here', 'uni_sub': 'We will suggest the right tools for it',
  'uni_pick': 'choose a tool:', 'uni_none': 'No tool found for this file type.',
  'favorites': 'Your favorites', 'no_results': 'No tool found. Try another word.',
  'n_tools': '{n} tools', 'cat_title': 'Free Online {cat} Tools | {site}', 'cat_h1': '{cat} tools',
  'privacy': 'Processed on your device — nothing is uploaded.',
  'privacy_net': 'This tool needs an internet connection for part of its work.',
  'howto_title': 'How to use {name}',
  'howto_file_1': 'Drop your file(s) into the box or click to choose them.',
  'howto_file_2': 'Adjust the options — the preview updates instantly.',
  'howto_file_3': 'Click the button and download the result.',
  'howto_text_1': 'Type or paste your text in the input box.',
  'howto_text_2': 'Choose the options you need.',
  'howto_text_3': 'The result appears instantly — copy it with one click.',
  'howto_calc_1': 'Enter your values.',
  'howto_calc_2': 'Results are calculated instantly as you type.',
  'howto_calc_3': 'Copy or use the results.',
  'howto_gen_1': 'Choose your settings.',
  'howto_gen_2': 'Preview the result instantly.',
  'howto_gen_3': 'Copy or download it.',
  'faq_title': 'Frequently asked questions',
  'faq_privacy_q': 'Are my files or data uploaded to a server?',
  'faq_privacy_a': 'No. The tool runs entirely in your browser and nothing you enter or select is sent to any server.',
  'faq_free_q': 'Is it free?', 'faq_free_a': 'Yes, completely free, with no sign-up, no watermark and no usage limits.',
  'faq_device_q': 'Does it work on mobile?', 'faq_device_a': 'Yes. It works in any modern browser on phones, tablets and computers.',
  'related': 'Related tools',
  'about_p1': '{site} is a collection of {n} free tools for everyday work: images, PDF, text, audio, video, calculations and developer tasks.',
  'about_h_priv': 'Privacy first',
  'about_l1': 'All tools run inside your browser. We never upload your files or text.',
  'about_l2': 'No sign-up and no email required.', 'about_l3': 'No watermarks on your files.',
  'about_l4': 'We use Google Fonts and the Buy Me a Coffee button, which may log visits under their own policies.',
  'about_support': 'If the tools help you, you can support the project with a coffee:',
  # used from JS (listed in UI_JS)
  'copied': 'Copied ✓', 'copy': 'Copy', 'download': 'Download', 'download_all': 'Download all', 'clear': 'Clear',
  'bad_type': 'Unsupported file type', 'cant_open': 'Could not open', 'error': 'Error', 'processing': 'Processing…',
  'done': 'Done ✓', 'result': 'Result', 'results': 'Results', 'preview': 'Preview', 'remove': 'Remove',
  'drop_files': 'Drop files here or click to choose', 'drop_file': 'Drop a file here or click to choose',
  'multi_ok': 'you can select several files', 'local_only': 'Files stay on your device',
  'input': 'Input', 'output': 'Output', 'text_ph': 'Type or paste text here…', 'use_output': 'Use result as input',
  'start_over': 'Start over', 'pages': 'pages', 'page': 'Page', 'saved': 'saved', 'size': 'Size', 'width': 'Width', 'height': 'Height',
  'quality': 'Quality', 'format': 'Format', 'same_format': 'Same as original', 'color': 'Color', 'background': 'Background',
  'options': 'Options', 'generate': 'Generate', 'start': 'Start', 'stop': 'Stop', 'reset': 'Reset', 'pause': 'Pause',
  'add_fav': 'Add to favorites', 'in_fav': 'In favorites', 'lang_banner': 'This page is available in your language:',
  'first_preview': 'preview of the first file', 'invalid': 'Invalid input', 'found': 'Found: {n}', 'swap': 'Swap',
  'yes': 'Yes', 'no': 'No', 'total': 'Total', 'from': 'From', 'to': 'To', 'value': 'Value', 'unit': 'Unit',
  'pages_ph': 'e.g. 1-3, 5, 8-10', 'pages_all': 'Pages (leave empty = all pages)', 'range_err': 'Pages out of range (the file has {n} pages): {p}',
  'range_fmt': 'Invalid page format: {p}', 'pdf_err': 'Could not read the PDF (it may be damaged or password protected)',
  'tool_load': 'Loading tool…', 'mb_warn': 'Large files may take a while.', 'not_supported': 'Your browser does not support this feature.',
}
from ui2 import UI2
UI.update(UI2)
UI_JS = {'copied','copy','download','download_all','clear','bad_type','cant_open','error','processing','done','result','results','preview','remove',
         'drop_files','drop_file','multi_ok','local_only','input','output','text_ph','use_output','start_over','pages','page','saved','size','width','height',
         'quality','format','same_format','color','background','options','generate','start','stop','reset','pause','add_fav','in_fav','lang_banner',
         'first_preview','invalid','found','swap','yes','no','total','from','to','value','unit','pages_ph','pages_all','range_err','range_fmt','pdf_err',
         'tool_load','mb_warn','not_supported','uni_none'}

# Page families: name/desc templates with {vars}. Vars starting with '@' are translated via WORDS keys.
FAMS = {}
WORDS = {}
PAGES = []

def page(slug, engine, cat, icon, name=None, desc=None, params=None, kw='', fam=None, vars=None):
    p = dict(slug=slug, engine=engine, cat=cat, icon=icon, params=params or {}, kw=kw)
    if fam: p['fam'] = fam; p['vars'] = vars or {}
    else: p['name'] = name; p['desc'] = desc
    PAGES.append(p)

def fam(key, name, desc): FAMS[key] = (name, desc)
def word(key, en): WORDS[key] = en

from catalog_pages import *  # noqa: E402,F401  (fills PAGES/FAMS/WORDS)
