# -*- coding: utf-8 -*-
"""All tool pages. English text here is the translation source."""
from catalog import page, fam, word

# ============================ IMAGES ============================
page('compress-image', 'compress', 'images', '🗜️', 'Compress Image', 'Reduce JPG, PNG and WEBP file size by up to 90% while keeping quality.', kw='optimize shrink reduce size')
fam('compressfmt', 'Compress {a}', 'Make {a} images smaller in bulk without visible quality loss.')
for a, t in [('JPG', 'image/jpeg'), ('PNG', 'image/png'), ('WEBP', 'image/webp')]:
    page(f'compress-{a.lower()}', 'compress', 'images', '🗜️', fam='compressfmt', vars={'a': a}, params={'set': {'fmt': t if a != 'PNG' else 'keep'}})
fam('compresskb', 'Compress Image to {a}', 'Shrink any photo to under {a} — perfect for online forms and uploads.')
for kb in [20, 50, 100, 200, 500, 1024]:
    lab = f'{kb} KB' if kb < 1024 else '1 MB'
    page(f'compress-image-to-{kb}kb' if kb < 1024 else 'compress-image-to-1mb', 'compress', 'images', '🎯', fam='compresskb', vars={'a': lab}, params={'set': {'mode': 'target', 'kb': kb}})

page('convert-image', 'convert', 'images', '🔄', 'Image Converter', 'Convert images between JPG, PNG, WEBP, BMP and ICO in bulk.', kw='format change')
fam('conv', '{a} to {b}', 'Convert {a} images to {b} in seconds, in bulk, right in your browser.')
FMTS = {'JPG': 'image/jpeg', 'PNG': 'image/png', 'WEBP': 'image/webp', 'BMP': 'image/bmp', 'ICO': 'image/x-icon'}
for a in ['JPG', 'PNG', 'WEBP', 'GIF', 'BMP', 'SVG', 'AVIF', 'ICO', 'HEIC']:
    for b in ['JPG', 'PNG', 'WEBP'] + (['ICO'] if a in ('PNG', 'JPG') else []) + (['BMP'] if a in ('PNG', 'JPG') else []):
        if a == b: continue
        if a == 'HEIC' and b == 'WEBP': continue
        page(f'{a.lower()}-to-{b.lower()}', 'convert', 'images', '🔄', fam='conv', vars={'a': a, 'b': b}, params={'set': {'fmt': FMTS[b]}})
page('jpeg-to-jpg', 'convert', 'images', '🔄', 'JPEG to JPG', 'Rename and re-save JPEG / JFIF images as standard .jpg files.', params={'set': {'fmt': 'image/jpeg'}})
page('jfif-to-jpg', 'convert', 'images', '🔄', 'JFIF to JPG', 'Convert JFIF images to regular JPG files that open everywhere.', params={'set': {'fmt': 'image/jpeg'}})

page('resize-image', 'resize', 'images', '📐', 'Resize Image', 'Change image dimensions in pixels, percent or print size, in bulk.', kw='dimensions scale')
page('resize-image-percent', 'resize', 'images', '📐', 'Resize Image by Percentage', 'Scale images up or down by a percentage while keeping proportions.', params={'set': {'mode': 'pct'}})
page('resize-image-cm', 'resize', 'images', '📏', 'Resize Image in cm / inches', 'Set an exact print size in centimeters, millimeters or inches with DPI.', params={'set': {'mode': 'print'}})
page('upscale-image', 'resize', 'images', '🔍', 'Enlarge Image (2×)', 'Make small images bigger with smooth high-quality scaling.', params={'set': {'mode': 'pct', 'pct': 200}})
page('passport-photo', 'resize', 'images', '🪪', 'Passport Photo Size (35×45 mm)', 'Resize a photo to 35×45 mm at 300 DPI for passport and visa forms.', params={'set': {'mode': 'print', 'pw': 35, 'ph': 45, 'u': 'mm', 'dpi': 300}})
fam('social', '{a} Image Resizer', 'Resize photos to the exact {a} size: {b}.')
for slug, a, b, size in [('instagram-post-size', 'Instagram Post', '1080×1080', '1080x1080'), ('instagram-portrait-size', 'Instagram Portrait', '1080×1350', '1080x1350'),
                         ('instagram-story-size', 'Instagram Story', '1080×1920', '1080x1920'), ('tiktok-video-cover-size', 'TikTok', '1080×1920', '1080x1920'),
                         ('youtube-thumbnail-size', 'YouTube Thumbnail', '1280×720', '1280x720'), ('youtube-banner-size', 'YouTube Banner', '2560×1440', '2560x1440'),
                         ('twitter-header-size', 'X / Twitter Header', '1500×500', '1500x500'), ('twitter-post-size', 'X / Twitter Post', '1600×900', '1600x900'),
                         ('facebook-cover-size', 'Facebook Cover', '851×315', '851x315'), ('facebook-post-size', 'Facebook Post', '1200×630', '1200x630'),
                         ('linkedin-banner-size', 'LinkedIn Banner', '1584×396', '1584x396'), ('linkedin-post-size', 'LinkedIn Post', '1200×628', '1200x628'),
                         ('pinterest-pin-size', 'Pinterest Pin', '1000×1500', '1000x1500'), ('whatsapp-dp-size', 'WhatsApp Profile Picture', '500×500', '500x500'),
                         ('og-image-size', 'Open Graph (link preview)', '1200×630', '1200x630'), ('github-social-preview', 'GitHub Social Preview', '1280×640', '1280x640')]:
    page(slug, 'fitsize', 'images', '📱', fam='social', vars={'a': a, 'b': b}, params={'set': {'size': size}})
page('social-media-image-resizer', 'fitsize', 'images', '📱', 'Social Media Image Resizer', 'Resize images for Instagram, TikTok, YouTube, X, Facebook, LinkedIn and more.')
page('square-image', 'border', 'images', '⬜', 'Make Image Square (No Crop)', 'Fit any photo into a square with a colored or white background — perfect for Instagram.', params={'set': {'square': True, 'p': 0}})
page('add-border-to-image', 'border', 'images', '🖼️', 'Add Border to Image', 'Add a colored frame, padding or shadow around your photos.')

page('rotate-image', 'rotate', 'images', '🔃', 'Rotate Image', 'Rotate images 90°, 180° or any custom angle.')
page('flip-image', 'rotate', 'images', '↔️', 'Flip / Mirror Image', 'Flip images horizontally or vertically to create a mirror effect.', params={'set': {'rot': '0', 'fh': True}})
page('crop-image', 'crop', 'images', '✂️', 'Crop Image', 'Crop images to 1:1, 16:9, 4:5 or a custom size with a movable focus point.')
page('crop-image-square', 'crop', 'images', '⬛', 'Crop Image to Square', 'Crop photos to a perfect 1:1 square for profiles and posts.', params={'set': {'ratio': '1:1'}})
page('crop-image-circle', 'crop', 'images', '⭕', 'Crop Image to Circle', 'Cut a circle out of any photo with a transparent background.', params={'set': {'ratio': '1:1', 'shape': 'circle'}})
page('crop-image-16-9', 'crop', 'images', '🖥️', 'Crop Image to 16:9', 'Crop images to widescreen 16:9 for videos, slides and banners.', params={'set': {'ratio': '16:9'}})
page('round-image', 'round', 'images', '⭕', 'Circle Profile Picture', 'Turn your photo into a round profile picture with an optional border.')
page('rounded-corners', 'round', 'images', '▢', 'Round Image Corners', 'Add rounded corners to images with a transparent background.', params={'set': {'mode': 'round'}})

page('photo-editor', 'filters', 'images', '🎛️', 'Photo Editor (Adjust Colors)', 'Adjust brightness, contrast, saturation, sharpness and more.')
fam('filter', '{a} Image', 'Apply a {a} effect to your photos instantly, in bulk.')
for slug, a, st in [('grayscale-image', '@w.grayscale', {'g': 100}), ('sepia-image', '@w.sepia', {'sp': 100}), ('invert-image', '@w.invert', {'inv': True}),
                    ('blur-image', '@w.blur', {'bl': 6}), ('sharpen-image', '@w.sharpen', {'sharp': 40}), ('brighten-image', '@w.brighten', {'b': 135}),
                    ('darken-image', '@w.darken', {'b': 70}), ('saturate-image', '@w.saturate', {'s': 180}), ('vignette-image', '@w.vignette', {'vig': 60}),
                    ('transparent-image-opacity', '@w.semitransparent', {'op': 50})]:
    page(slug, 'filters', 'images', '🎨', fam='filter', vars={'a': a}, params={'set': st})
word('w.grayscale', 'Black & White'); word('w.sepia', 'Sepia'); word('w.invert', 'Invert Colors'); word('w.blur', 'Blur'); word('w.sharpen', 'Sharpen')
word('w.brighten', 'Brighten'); word('w.darken', 'Darken'); word('w.saturate', 'Vibrant Colors'); word('w.vignette', 'Vignette'); word('w.semitransparent', 'Semi-transparent')
page('pixelate-image', 'pixelate', 'images', '🟦', 'Pixelate / Censor Image', 'Pixelate or blur a whole image to hide sensitive details.')
page('add-text-to-image', 'watermark', 'images', '✍️', 'Add Text to Image', 'Write text on photos in any language, with font, color, outline and shadow.', params={'set': {'pos': 'c', 'op': 100, 'size': 7}})
page('watermark-image', 'watermark', 'images', '©️', 'Watermark Images', 'Protect your photos with a text watermark, single or tiled, in bulk.')
page('meme-generator', 'meme', 'images', '😂', 'Meme Generator', 'Add classic top and bottom meme text to any picture.')
page('remove-exif', 'exif', 'images', '🕵️', 'Remove EXIF & Location', 'Strip GPS location, camera and date metadata from photos before sharing.')
page('svg-to-png-hd', 'svgraster', 'images', '✒️', 'SVG to PNG (High Resolution)', 'Render SVG vector files to PNG, JPG or WEBP at any resolution.')
page('remove-white-background', 'transparent', 'images', '🪄', 'Remove White Background', 'Make white or solid-color backgrounds transparent (great for logos and signatures).')
page('make-color-transparent', 'transparent', 'images', '🎯', 'Make a Color Transparent', 'Pick any color and make it transparent, with tolerance and soft edges.', params={'set': {'flood': False}})
page('instagram-grid-maker', 'gridsplit', 'images', '▦', 'Instagram Grid Maker', 'Split one image into a 3×3 (or any) grid of tiles for a puzzle feed.')
page('split-image', 'gridsplit', 'images', '🧩', 'Split Image into Pieces', 'Cut an image into equal rows and columns and download them as a ZIP.', params={'set': {'cols': 2, 'rows': 1}})
page('image-to-ascii', 'ascii', 'images', '🔣', 'Image to ASCII Art', 'Turn any picture into text art made of characters.')

# ============================ TEXT ============================
page('case-converter', 'case', 'text', '🔠', 'Case Converter', 'Convert text to UPPERCASE, lowercase, Title Case, camelCase and more.')
fam('casefam', '{a} Converter', 'Convert any text to {a} instantly.')
for slug, a, m in [('uppercase', 'UPPERCASE', 'upper'), ('lowercase', 'lowercase', 'lower'), ('title-case', 'Title Case', 'title'), ('sentence-case', 'Sentence case', 'sentence'),
                   ('camel-case', 'camelCase', 'camel'), ('snake-case', 'snake_case', 'snake'), ('kebab-case', 'kebab-case', 'kebab'), ('alternating-case', 'aLtErNaTiNg cAsE', 'alt')]:
    page(slug + '-converter', 'case', 'text', '🔠', fam='casefam', vars={'a': a}, params={'set': {'mode': m}})
page('remove-duplicate-lines', 'dedupe', 'text', '🧹', 'Remove Duplicate Lines', 'Delete repeated lines from any list and keep only unique ones.')
page('sort-lines', 'sortlines', 'text', '↕️', 'Sort Lines', 'Sort lines alphabetically, numerically, by length or shuffle them.')
page('shuffle-lines', 'sortlines', 'text', '🔀', 'Shuffle Lines (Randomize List)', 'Randomly reorder the lines of any list.', params={'set': {'mode': 'rand'}})
page('clean-text', 'clean', 'text', '🧽', 'Text Cleaner', 'Remove extra spaces, empty lines and invisible characters in one click.')
page('remove-line-breaks', 'clean', 'text', '↩️', 'Remove Line Breaks', 'Join broken lines into continuous paragraphs (great for copied PDF text).', params={'set': {'join': True}})
page('remove-empty-lines', 'clean', 'text', '🫥', 'Remove Empty Lines', 'Delete blank lines from text.', params={'set': {'empty': True}})
page('remove-extra-spaces', 'clean', 'text', '␣', 'Remove Extra Spaces', 'Collapse multiple spaces into one and trim every line.')
page('remove-characters', 'removechars', 'text', '✂️', 'Remove Characters', 'Remove numbers, punctuation, emojis, symbols or any characters from text.')
fam('removefam', 'Remove {a} from Text', 'Strip all {a} from your text in one click.')
for slug, a, w in [('remove-numbers', '@w.numbers', 'num'), ('remove-punctuation', '@w.punctuation', 'punct'), ('remove-emojis', '@w.emojis', 'emoji'), ('remove-special-characters', '@w.special', 'symbols')]:
    page(slug, 'removechars', 'text', '✂️', fam='removefam', vars={'a': a}, params={'set': {'what': w}})
word('w.numbers', 'Numbers'); word('w.punctuation', 'Punctuation'); word('w.emojis', 'Emojis'); word('w.special', 'Special Characters')
page('reverse-text', 'reverse', 'text', '🔁', 'Reverse Text', 'Reverse characters, words or lines.')
page('find-and-replace', 'findreplace', 'text', '🔍', 'Find and Replace', 'Find and replace words or regex patterns across your whole text.')
page('add-line-numbers', 'linenum', 'text', '🔢', 'Add Line Numbers', 'Number every line of a text in the format you want.')
page('add-prefix-suffix', 'affix', 'text', '➕', 'Add Prefix / Suffix to Lines', 'Add text to the beginning or end of every line.')
page('split-text', 'joinsplit', 'text', '✂️', 'Split Text into Lines', 'Split text by comma or any separator into separate lines.')
page('join-lines', 'joinsplit', 'text', '🔗', 'Join Lines', 'Merge lines into one line with a comma or any separator.', params={'set': {'mode': 'join'}})
page('text-repeater', 'repeat', 'text', '🔂', 'Text Repeater', 'Repeat a word or text up to 10,000 times.')
page('word-wrap', 'wrap', 'text', '↪️', 'Word Wrap Text', 'Wrap long lines at a maximum number of characters.')
page('strip-html', 'striphtml', 'text', '🏷️', 'HTML to Plain Text', 'Remove all HTML tags and get clean readable text.')
page('extract-emails', 'extract', 'text', '📧', 'Extract Emails', 'Pull every email address out of any text.', params={'set': {'mode': 'email'}})
page('extract-urls', 'extract', 'text', '🔗', 'Extract URLs', 'Find and list all links in a text.', params={'set': {'mode': 'url'}})
page('extract-phone-numbers', 'extract', 'text', '📱', 'Extract Phone Numbers', 'Find all phone numbers in a text.', params={'set': {'mode': 'phone'}})
page('extract-numbers', 'extract', 'text', '🔢', 'Extract Numbers', 'List all numbers found in a text.', params={'set': {'mode': 'num'}})
page('extract-hashtags', 'extract', 'social', '#️⃣', 'Extract Hashtags', 'Collect all hashtags from captions or posts.', params={'set': {'mode': 'hashtag'}})
page('upside-down-text', 'upside', 'social', '🙃', 'Upside Down Text', 'Flip your text upside down ʇxǝʇ uʍop ǝpısdn for social media.')
page('morse-code-translator', 'morse', 'text', '📡', 'Morse Code Translator', 'Translate text to Morse code and back, including Arabic.')
page('nato-phonetic-alphabet', 'nato', 'text', '🎖️', 'NATO Phonetic Alphabet', 'Spell text with the NATO alphabet: Alfa, Bravo, Charlie…')
page('caesar-cipher', 'caesar', 'security', '🏛️', 'Caesar Cipher / ROT13', 'Encode and decode Caesar, ROT13, ROT47 and Atbash ciphers.')
page('remove-accents', 'accents', 'text', 'é', 'Remove Accents', 'Strip accents and diacritics: café → cafe, Ü → U.')
page('word-frequency', 'wordfreq', 'text', '📊', 'Word Frequency Counter', 'Count how often each word appears in a text.')

# ============================ LANGUAGE ============================
page('remove-arabic-diacritics', 'tashkeel', 'language', 'ـً', 'Remove Arabic Diacritics (Tashkeel)', 'Remove harakat and tashkeel from Arabic text, with optional letter normalization.')
page('arabic-numbers-converter', 'digits', 'language', '٣', 'Arabic ↔ English Numbers', 'Convert digits between Arabic-Indic (١٢٣), Persian (۱۲۳), Hindi and Western (123).')
page('persian-numbers-converter', 'digits', 'language', '۳', 'Persian Numbers Converter', 'Convert Western digits to Persian (۱۲۳) and back.', params={'set': {'mode': 'fa'}})
page('keyboard-layout-fixer', 'keyboard', 'language', '⌨️', 'Wrong Keyboard Layout Fixer', 'Typed “hgsghl” instead of “السلام”? Fix text typed in the wrong keyboard language.')
page('russian-keyboard-fixer', 'keyboard', 'language', '⌨️', 'Russian Keyboard Layout Fixer', 'Convert text typed in the wrong layout between English and Russian (ghbdtn → привет).', params={'set': {'lang': 'ru'}})
page('persian-keyboard-fixer', 'keyboard', 'language', '⌨️', 'Persian Keyboard Layout Fixer', 'Fix text typed with the wrong English / Persian keyboard layout.', params={'set': {'lang': 'fa'}})

# ============================ DEV ============================
page('json-formatter', 'json', 'dev', '{ }', 'JSON Formatter & Validator', 'Format, validate and minify JSON with exact error positions.')
page('json-minifier', 'json', 'dev', '{ }', 'JSON Minifier', 'Compress JSON by removing all whitespace.', params={'set': {'mode': 'min'}})
page('base64-encode', 'base64', 'dev', '🔤', 'Base64 Encode', 'Encode text to Base64 with full UTF-8 support.')
page('base64-decode', 'base64', 'dev', '🔓', 'Base64 Decode', 'Decode Base64 back to readable text.', params={'set': {'mode': 'dec'}})
page('base32-encode-decode', 'base32', 'dev', '🔤', 'Base32 Encode / Decode', 'Encode and decode Base32 text (RFC 4648).')
page('url-encode-decode', 'urlenc', 'dev', '🌐', 'URL Encode / Decode', 'Encode or decode URLs and query parameters (percent-encoding).')
page('html-entities', 'htmlent', 'dev', '&;', 'HTML Entity Encode / Decode', 'Escape special characters to HTML entities or decode them back.')
page('json-to-csv', 'jsoncsv', 'dev', '📑', 'JSON to CSV', 'Convert a JSON array into a CSV file that opens in Excel.')
page('csv-to-json', 'jsoncsv', 'dev', '🧾', 'CSV to JSON', 'Convert CSV data into a JSON array of objects.', params={'set': {'mode': 'c2j'}})
page('yaml-to-json', 'yaml', 'dev', '📄', 'YAML to JSON', 'Convert YAML configuration to JSON.')
page('json-to-yaml', 'yaml', 'dev', '📄', 'JSON to YAML', 'Convert JSON to clean YAML.', params={'set': {'mode': 'j2y'}})
page('xml-formatter', 'xml', 'dev', '📰', 'XML Formatter', 'Format, validate and minify XML.')
page('xml-to-json', 'xml', 'dev', '🔁', 'XML to JSON', 'Convert XML documents to JSON.', params={'set': {'mode': 'json'}})
page('json-to-xml', 'json2xml', 'dev', '🔁', 'JSON to XML', 'Convert JSON data to XML.')
page('html-formatter', 'beautify', 'dev', '🧱', 'HTML Formatter', 'Beautify messy HTML code with proper indentation.')
page('css-formatter', 'beautify', 'dev', '🎀', 'CSS Formatter & Minifier', 'Beautify or minify CSS code.', params={'set': {'lang': 'css'}})
page('javascript-formatter', 'beautify', 'dev', '📜', 'JavaScript Formatter', 'Beautify and re-indent JavaScript code.', params={'set': {'lang': 'js'}})
page('html-minifier', 'beautify', 'dev', '🗜️', 'HTML Minifier', 'Minify HTML by removing comments and whitespace.', params={'set': {'mode': 'min'}})
page('sql-formatter', 'sqlfmt', 'dev', '🗃️', 'SQL Formatter', 'Format SQL queries for MySQL, PostgreSQL, SQL Server and more.')
page('markdown-to-html', 'md2html', 'dev', '⬇️', 'Markdown to HTML', 'Convert Markdown to HTML with a live preview.')
page('html-to-markdown', 'html2md', 'dev', 'Ⓜ️', 'HTML to Markdown', 'Convert HTML into clean Markdown.')
page('text-to-binary', 'textbin', 'dev', '0️⃣', 'Text to Binary', 'Convert text to binary code and back.')
page('text-to-hex', 'textbin', 'dev', '🔣', 'Text to Hex', 'Convert text to hexadecimal bytes and back.', params={'set': {'mode': 'hex'}})
page('binary-to-text', 'textbin', 'dev', '📝', 'Binary to Text', 'Decode binary, hex or decimal bytes into readable text.', params={'set': {'mode': 'text'}})
page('slug-generator', 'slug', 'dev', '🔗', 'Slug Generator', 'Turn titles into SEO-friendly URL slugs.')
page('jwt-decoder', 'jwt', 'dev', '🎟️', 'JWT Decoder', 'Decode JSON Web Tokens and check expiry dates.')
page('unicode-escape', 'unicodeesc', 'dev', '\\u', 'Unicode Escape / Unescape', 'Convert text to \\u escapes, HTML codes or U+ code points and back.')
page('json-escape', 'jsonesc', 'dev', '"\\"', 'JSON String Escape', 'Escape or unescape text for use inside JSON strings.')
page('query-string-parser', 'querystr', 'dev', '❓', 'Query String to JSON', 'Parse URL query strings into JSON and build them back.')
page('html-viewer', 'htmlprev', 'dev', '👁️', 'HTML Viewer / Live Preview', 'Paste HTML and see it rendered live in a sandbox.')
page('csv-to-markdown-table', 'csvtable', 'dev', '📋', 'CSV to Table (Markdown / HTML / SQL)', 'Turn CSV into Markdown tables, HTML tables, ASCII tables or SQL INSERTs.')

# ============================ PDF ============================
page('merge-pdf', 'pdfmerge', 'pdf', '📚', 'Merge PDF', 'Combine multiple PDF files (and images) into one PDF in any order.', kw='combine join')
page('split-pdf', 'pdfsplit', 'pdf', '✂️', 'Split PDF', 'Split a PDF into single pages, ranges or every N pages.')
page('extract-pdf-pages', 'pdfsplit', 'pdf', '📑', 'Extract PDF Pages', 'Pick pages from a PDF and save them as a new file.', params={'set': {'mode': 'extract'}})
page('pdf-odd-even-pages', 'pdfsplit', 'pdf', '🔢', 'Extract Odd / Even Pages', 'Save only the odd or even pages of a PDF (for duplex printing).', params={'set': {'mode': 'odd'}})
page('rotate-pdf', 'pdfrotate', 'pdf', '🔃', 'Rotate PDF', 'Rotate all or selected PDF pages by 90° or 180° and save.')
page('delete-pdf-pages', 'pdfdelete', 'pdf', '🗑️', 'Delete PDF Pages', 'Remove unwanted pages from a PDF.')
page('reorder-pdf-pages', 'pdforder', 'pdf', '🔀', 'Reorder PDF Pages', 'Change the order of PDF pages, reverse them or duplicate them.')
page('reverse-pdf', 'pdforder', 'pdf', '🔁', 'Reverse PDF Page Order', 'Flip the page order of a PDF: last page first.', params={'set': {'mode': 'rev'}})
page('add-page-numbers-to-pdf', 'pdfnumbers', 'pdf', '#️⃣', 'Add Page Numbers to PDF', 'Number PDF pages with your choice of position, style and start number.')
page('pdf-header-footer', 'pdfheader', 'pdf', '🏷️', 'PDF Header & Footer', 'Stamp a header or footer text (with page number and date) on every page.')
page('watermark-pdf', 'pdfwatermark', 'pdf', '💧', 'Watermark PDF', 'Add a text watermark like CONFIDENTIAL or DRAFT to PDF pages.')
page('edit-pdf-metadata', 'pdfmeta', 'pdf', '🏷️', 'Edit PDF Metadata', 'Change the title, author and keywords of a PDF, or remove them.')
page('resize-pdf', 'pdfresize', 'pdf', '📐', 'Resize PDF Pages (A4 / Letter)', 'Convert PDF pages to A4, Letter, A3 or A5 while keeping content centered.')
page('crop-pdf', 'pdfresize', 'pdf', '✂️', 'Crop PDF Margins', 'Trim white margins from PDF pages.', params={'set': {'mode': 'crop'}})
page('pdf-n-up', 'pdfnup', 'pdf', '🗂️', 'Multiple Pages per Sheet (N-up)', 'Put 2, 4, 6, 9 or 16 PDF pages on one sheet to save paper.')
page('add-blank-page-to-pdf', 'pdfblank', 'pdf', '📃', 'Add Blank Pages to PDF', 'Insert empty pages at the start, end or between PDF pages.')
page('unlock-pdf', 'pdfunlock', 'pdf', '🔓', 'Remove PDF Restrictions', 'Remove copy, edit and print restrictions from PDFs that open without a password.')
page('pdf-to-image', 'pdf2img', 'pdf', '🖼️', 'PDF to Image', 'Convert PDF pages to high-quality JPG, PNG or WEBP images.')
fam('pdf2', 'PDF to {a}', 'Convert every PDF page to a {a} image at the resolution you choose.')
for a, t in [('JPG', 'image/jpeg'), ('PNG', 'image/png'), ('WEBP', 'image/webp')]:
    page(f'pdf-to-{a.lower()}', 'pdf2img', 'pdf', '🖼️', fam='pdf2', vars={'a': a}, params={'set': {'fmt': t}})
page('pdf-to-text', 'pdf2text', 'pdf', '📝', 'PDF to Text', 'Extract all text from a PDF into plain text you can copy.')
page('compress-pdf', 'pdfraster', 'pdf', '🗜️', 'Compress PDF', 'Shrink large scanned PDFs by re-compressing their pages.')
page('grayscale-pdf', 'pdfraster', 'pdf', '⚫', 'Grayscale PDF', 'Convert a color PDF to black and white for cheaper printing.', params={'set': {'gray': True, 'dpi': '150'}})
page('pdf-info', 'pdfinfo', 'pdf', 'ℹ️', 'PDF Info & Page Count', 'See page count, page size, version and metadata of any PDF.')
page('images-to-pdf', 'img2pdf', 'pdf', '📄', 'Images to PDF', 'Turn photos and scans into a single PDF, with page size and margins.')
fam('topdf', '{a} to PDF', 'Convert {a} images to a PDF document in seconds.')
for a in ['JPG', 'PNG', 'WEBP', 'HEIC', 'GIF']:
    page(f'{a.lower()}-to-pdf', 'img2pdf', 'pdf', '📄', fam='topdf', vars={'a': a})
page('text-to-pdf', 'text2pdf', 'pdf', '📝', 'Text to PDF', 'Convert plain text in any language (Arabic, Hindi, Chinese…) into a PDF.')
page('sign-pdf', 'pdfsign', 'pdf', '✍️', 'Sign PDF', 'Draw or type your signature and place it on any PDF page.')

# ============================ CONVERTERS ============================
page('unit-converter', 'units', 'convert', '📏', 'Unit Converter', 'Convert length, weight, temperature, area, volume, speed, data and more.')
fam('ucat', '{a} Converter', 'Convert between all common {a} units instantly.')
for cat, word_ in [('length', 'Length'), ('weight', 'Weight'), ('temperature', 'Temperature'), ('area', 'Area'), ('volume', 'Volume'), ('speed', 'Speed'), ('time', 'Time'),
                   ('data', 'Data Storage'), ('speeddata', 'Data Transfer Rate'), ('energy', 'Energy'), ('pressure', 'Pressure'), ('power', 'Power'), ('angle', 'Angle'),
                   ('frequency', 'Frequency'), ('fuel', 'Fuel Economy'), ('force', 'Force'), ('torque', 'Torque'), ('cooking', 'Cooking Measurement')]:
    word('w.' + cat, word_)
    page(f'{cat}-converter' if cat != 'speeddata' else 'data-transfer-rate-converter', 'units', 'convert', '📏', fam='ucat', vars={'a': '@w.' + cat}, params={'set': {'cat': cat}})
fam('upair', '{a} to {b}', 'Convert {a} to {b} ({x} → {y}) with a full conversion table.')
PAIRS = [('length','cm','in'),('length','in','cm'),('length','m','ft'),('length','ft','m'),('length','km','mi'),('length','mi','km'),('length','mm','in'),('length','in','mm'),('length','m','yd'),('length','ft','cm'),
         ('weight','kg','lb'),('weight','lb','kg'),('weight','g','oz'),('weight','oz','g'),('weight','st','kg'),('weight','kg','st'),('weight','ct','g'),
         ('temperature','c','f'),('temperature','f','c'),('temperature','c','k'),('temperature','k','c'),
         ('area','m2','ft2'),('area','ft2','m2'),('area','ac','ha'),('area','ha','ac'),('area','km2','mi2'),
         ('volume','l','gal'),('volume','gal','l'),('volume','ml','floz'),('volume','floz','ml'),('volume','cup','ml'),('volume','l','ukgal'),
         ('speed','kmh','mph'),('speed','mph','kmh'),('speed','kn','kmh'),('speed','mps','kmh'),
         ('data','MB','GB'),('data','GB','MB'),('data','KB','MB'),('data','GB','TB'),('data','MiB','MB'),
         ('speeddata','mbps','MBps'),('energy','kwh','j'),('energy','kcal','kj'),('pressure','psi','bar'),('pressure','bar','psi'),('power','hp','kw'),('power','kw','hp'),
         ('angle','deg','rad'),('angle','rad','deg'),('fuel','mpg','l100'),('fuel','l100','mpg'),('fuel','kml','l100'),('time','h','min'),('time','d','h'),('torque','nm','lbft')]
for cat, a, b in PAIRS:
    page(f'{a.lower()}-to-{b.lower()}' + ('' if cat not in ('data',) or a.lower() != b.lower() else ''), 'units', 'convert', '🔁', fam='upair',
         vars={'a': f'@units.u_{cat}_{a}', 'b': f'@units.u_{cat}_{b}', 'x': a, 'y': b}, params={'set': {'cat': cat, 'from': a, 'to': b}})
page('number-base-converter', 'numbase', 'convert', '🔢', 'Number Base Converter', 'Convert numbers between binary, octal, decimal, hexadecimal and any base 2–36.')
fam('nbase', '{a} to {b}', 'Convert {a} numbers to {b} instantly, with big-number support.')
for a, b, f in [('Binary', 'Decimal', 2), ('Decimal', 'Binary', 10), ('Hex', 'Decimal', 16), ('Decimal', 'Hex', 10), ('Binary', 'Hex', 2), ('Hex', 'Binary', 16), ('Octal', 'Decimal', 8), ('Decimal', 'Octal', 10)]:
    page(f'{a.lower()}-to-{b.lower()}', 'numbase', 'convert', '🔢', fam='nbase', vars={'a': '@w.' + a.lower(), 'b': '@w.' + b.lower()}, params={'set': {'from': str(f)}})
word('w.binary', 'Binary'); word('w.decimal', 'Decimal'); word('w.hex', 'Hexadecimal'); word('w.octal', 'Octal')
page('roman-numerals-converter', 'roman', 'convert', '🏛️', 'Roman Numerals Converter', 'Convert numbers to Roman numerals (XLII) and back.')
page('number-to-words', 'num2words', 'convert', '🔤', 'Number to Words', 'Spell out numbers in words in 8 languages, with currency for cheques.')
page('tafqeet', 'num2words', 'language', '💵', 'Arabic Number to Words (Tafqeet)', 'Write amounts in Arabic words for cheques and invoices: KWD, SAR, AED, EGP and more.', params={'set': {'lang': 'ar', 'cur': 'KWD'}})
page('amount-in-words-cheque', 'num2words', 'calc', '🧾', 'Amount in Words for Cheques', 'Convert an amount into words with currency, ready for cheques and invoices.', params={'set': {'cur': 'USD'}})
page('hijri-date-converter', 'hijri', 'convert', '🌙', 'Hijri ↔ Gregorian Date Converter', 'Convert dates between the Hijri (Umm al-Qura) and Gregorian calendars.')
page('gregorian-to-hijri', 'hijri', 'language', '🌙', 'Gregorian to Hijri', 'Find the Hijri date of any Gregorian date.')
page('hijri-to-gregorian', 'hijri', 'language', '🌙', 'Hijri to Gregorian', 'Find the Gregorian date of any Hijri date.', params={'set': {'mode': 'h2g'}})
page('unix-timestamp-converter', 'timestamp', 'dev', '⏱️', 'Unix Timestamp Converter', 'Convert Unix epoch timestamps to dates and dates to timestamps.')

# ============================ CALCULATORS ============================
page('percentage-calculator', 'percent', 'calc', '%', 'Percentage Calculator', 'Calculate X% of Y, percentage change, increase and decrease.')
page('percentage-change-calculator', 'percent', 'calc', '📈', 'Percentage Change Calculator', 'Find the percentage increase or decrease between two numbers.', params={'set': {'mode': 'chg'}})
page('what-percent-calculator', 'percent', 'calc', '❓', 'What Percent Is X of Y', 'Find what percentage one number is of another.', params={'set': {'mode': 'is'}})
page('discount-calculator', 'discount', 'calc', '🏷️', 'Discount Calculator', 'Find the sale price and how much you save, with double discounts and tax.')
page('vat-calculator', 'vat', 'calc', '🧾', 'VAT / Sales Tax Calculator', 'Add or remove VAT or sales tax from any amount.')
fam('vatc', '{a} VAT Calculator ({b}%)', 'Add or remove {a} VAT at {b}% from any amount.')
for slug, a, r in [('saudi-vat-calculator', '@w.saudi', 15), ('uae-vat-calculator', '@w.uae', 5), ('bahrain-vat-calculator', '@w.bahrain', 10), ('oman-vat-calculator', '@w.oman', 5),
                   ('egypt-vat-calculator', '@w.egypt', 14), ('uk-vat-calculator', '@w.uk', 20), ('germany-vat-calculator', '@w.germany', 19), ('france-vat-calculator', '@w.france', 20),
                   ('turkey-kdv-calculator', '@w.turkey', 20), ('india-gst-calculator', '@w.india', 18)]:
    page(slug, 'vat', 'calc', '🧾', fam='vatc', vars={'a': a, 'b': r}, params={'set': {'r': r}})
for k, v in [('saudi', 'Saudi'), ('uae', 'UAE'), ('bahrain', 'Bahrain'), ('oman', 'Oman'), ('egypt', 'Egypt'), ('uk', 'UK'), ('germany', 'Germany'), ('france', 'France'), ('turkey', 'Turkey'), ('india', 'India (GST)')]:
    word('w.' + k, v)
page('tip-calculator', 'tip', 'calc', '💁', 'Tip & Bill Split Calculator', 'Calculate the tip and split the bill between friends.')
page('loan-calculator', 'loan', 'calc', '🏦', 'Loan Calculator', 'Monthly payment, total interest and yearly schedule for any loan.')
page('mortgage-calculator', 'loan', 'calc', '🏠', 'Mortgage Calculator', 'Estimate monthly mortgage payments with down payment and interest.', params={'set': {'price': 400000, 'down': 80000, 'years': 25}})
page('car-loan-calculator', 'loan', 'calc', '🚗', 'Car Loan Calculator', 'Calculate car installments with flat or reducing interest rates.', params={'set': {'price': 30000, 'down': 5000, 'years': 5, 'type': 'flat', 'rate': 3.5}})
page('personal-loan-calculator', 'loan', 'calc', '💳', 'Personal Loan Calculator', 'See installments and total cost of a personal loan.', params={'set': {'price': 15000, 'years': 4, 'rate': 6}})
page('compound-interest-calculator', 'compound', 'calc', '📈', 'Compound Interest Calculator', 'See how savings grow with compound interest and monthly deposits.')
page('investment-calculator', 'compound', 'calc', '💹', 'Investment Growth Calculator', 'Project the future value of regular investments.', params={'set': {'p': 5000, 'm': 500, 'r': 8, 'y': 20}})
page('simple-interest-calculator', 'simpleint', 'calc', '➗', 'Simple Interest Calculator', 'Calculate simple interest and the total amount.')
page('savings-goal-calculator', 'savings', 'calc', '🐷', 'Savings Goal Calculator', 'How much to save each month to reach your goal.')
page('roi-calculator', 'roi', 'calc', '💰', 'ROI Calculator', 'Calculate return on investment and annualized return.')
page('profit-margin-calculator', 'margin', 'calc', '📊', 'Profit Margin Calculator', 'Find selling price, profit, margin and markup.')
page('markup-calculator', 'margin', 'calc', '🔼', 'Markup Calculator', 'Calculate the selling price from cost and markup percentage.', params={'set': {'mode': 'cu'}})
page('break-even-calculator', 'breakeven', 'calc', '⚖️', 'Break-Even Calculator', 'Find how many units you must sell to cover your costs.')
page('cagr-calculator', 'cagr', 'calc', '📈', 'CAGR Calculator', 'Compound annual growth rate between two values.')
page('salary-calculator', 'salary', 'calc', '💵', 'Salary Converter (Hourly ↔ Yearly)', 'Convert pay between hourly, daily, weekly, monthly and yearly.')
page('unit-price-calculator', 'unitprice', 'calc', '🛒', 'Unit Price Comparison', 'Compare two products to find which is the better deal per unit.')
page('fuel-cost-calculator', 'fuelcost', 'calc', '⛽', 'Fuel Cost Calculator', 'Estimate fuel cost for a trip and split it between passengers.')
page('electricity-cost-calculator', 'electricity', 'calc', '💡', 'Electricity Cost Calculator', 'Calculate how much an appliance costs to run per day, month and year.')
page('zakat-calculator', 'zakat', 'calc', '🕌', 'Zakat Calculator', 'Estimate zakat due on cash, gold, investments and business assets.')
page('bmi-calculator', 'bmi', 'calc', '⚖️', 'BMI Calculator', 'Calculate your body mass index in metric or imperial units.')
page('calorie-calculator', 'bmr', 'calc', '🔥', 'Calorie Calculator (TDEE / BMR)', 'Daily calories to maintain, lose or gain weight.')
page('body-fat-calculator', 'bodyfat', 'calc', '📐', 'Body Fat Calculator', 'Estimate body fat percentage with the U.S. Navy method.')
page('ideal-weight-calculator', 'idealweight', 'calc', '🎯', 'Ideal Weight Calculator', 'Ideal body weight by height using four common formulas.')
page('water-intake-calculator', 'water', 'calc', '💧', 'Water Intake Calculator', 'How much water you should drink per day.')
page('pregnancy-due-date-calculator', 'pregnancy', 'calc', '🤰', 'Pregnancy Due Date Calculator', 'Estimate your due date and how many weeks pregnant you are.')
page('ovulation-calculator', 'ovulation', 'calc', '🌸', 'Ovulation Calculator', 'Estimate ovulation and your fertile window.')
page('sleep-calculator', 'sleep', 'calc', '😴', 'Sleep Calculator', 'Best times to sleep or wake up based on 90-minute sleep cycles.')
page('age-calculator', 'age', 'calc', '🎂', 'Age Calculator', 'Exact age in years, months and days, plus your next birthday.')
page('date-difference-calculator', 'datediff', 'calc', '📆', 'Date Difference Calculator', 'Days, weeks, months and working days between two dates.')
page('business-days-calculator', 'datediff', 'calc', '🗓️', 'Working Days Calculator', 'Count working days between two dates (Mon–Fri or Sun–Thu).')
page('add-days-to-date', 'adddays', 'calc', '➕', 'Add / Subtract Days to a Date', 'Add or subtract days, weeks, months, years or business days.')
page('day-of-week-calculator', 'weekday', 'calc', '📅', 'What Day Is It? (Day of the Week)', 'Find the weekday, ISO week number and day of the year for any date.')
page('countdown-calculator', 'countdown', 'calc', '⏳', 'Countdown to a Date', 'Live countdown in days, hours, minutes and seconds to any date.')
page('time-calculator', 'timecalc', 'calc', '⏲️', 'Time Duration Calculator', 'Add up hours and minutes or calculate time between two clock times.')
page('work-hours-calculator', 'timecalc', 'calc', '🕘', 'Work Hours Calculator', 'Calculate hours worked between start and end time, minus breaks.', params={'set': {'mode': 'between'}})
page('average-calculator', 'stats', 'calc', '📊', 'Average Calculator (Mean, Median, Mode)', 'Mean, median, mode, range and standard deviation of a list of numbers.')
page('standard-deviation-calculator', 'stats', 'calc', 'σ', 'Standard Deviation Calculator', 'Calculate sample and population standard deviation and variance.')
page('weighted-average-calculator', 'average', 'calc', '⚖️', 'Weighted Average Calculator', 'Calculate a weighted average from values and weights.')
page('gpa-calculator', 'gpa', 'calc', '🎓', 'GPA Calculator', 'Calculate your GPA on a 4.0, 5.0 or 100 scale.')
page('gcd-lcm-calculator', 'gcdlcm', 'calc', '🔢', 'GCD & LCM Calculator', 'Greatest common divisor and least common multiple of several numbers.')
page('prime-number-checker', 'prime', 'calc', '🔍', 'Prime Number Checker & Factorization', 'Check if a number is prime and see its prime factors and divisors.')
page('quadratic-equation-solver', 'quadratic', 'calc', '📉', 'Quadratic Equation Solver', 'Solve ax² + bx + c = 0, including complex roots.')
page('ratio-calculator', 'ratio', 'calc', '➗', 'Ratio & Proportion Calculator', 'Solve A : B = C : X and simplify ratios.')
page('fraction-calculator', 'fraction', 'calc', '½', 'Fraction Calculator', 'Add, subtract, multiply and divide fractions with simplified results.')
page('area-calculator', 'shapes', 'calc', '📐', 'Area & Volume Calculator', 'Area, perimeter, volume and surface of circles, rectangles, spheres, cylinders and more.')
page('circle-area-calculator', 'shapes', 'calc', '⚪', 'Circle Area Calculator', 'Area and circumference of a circle from its radius.', params={'set': {'s': 'circle'}})
page('cylinder-volume-calculator', 'shapes', 'calc', '🛢️', 'Cylinder Volume Calculator', 'Volume and surface area of a cylinder.', params={'set': {'s': 'cyl'}})
page('random-number-generator', 'random', 'calc', '🎲', 'Random Number Generator', 'Generate random numbers in any range, unique or sorted.')
page('lottery-number-generator', 'random', 'utilities', '🎰', 'Lottery Number Generator', 'Pick random unique lottery numbers.', params={'set': {'min': 1, 'max': 49, 'count': 6, 'uniq': True, 'sort': True}})

# ============================ SECURITY ============================
page('password-generator', 'password', 'security', '🔑', 'Password Generator', 'Create strong random passwords with custom length and characters.')
page('pin-generator', 'password', 'security', '🔢', 'PIN Generator', 'Generate random secure PIN codes.', params={'set': {'kind': 'pin', 'len': 6}})
page('memorable-password-generator', 'password', 'security', '🧠', 'Memorable Password Generator', 'Pronounceable passwords that are easy to remember and type.', params={'set': {'kind': 'memorable', 'len': 12}})
page('wifi-password-generator', 'password', 'security', '📶', 'Wi-Fi Password Generator', 'Generate a strong WPA2/WPA3 Wi-Fi key.', params={'set': {'len': 20, 'sym': False}})
page('bulk-password-generator', 'password', 'security', '📚', 'Bulk Password Generator', 'Generate up to 500 strong passwords at once.', params={'set': {'count': 20}})
page('passphrase-generator', 'passphrase', 'security', '🗝️', 'Passphrase Generator', 'Create strong, easy-to-type passphrases from random words (Diceware).')
page('password-strength-checker', 'pwcheck', 'security', '🛡️', 'Password Strength Checker', 'Check how strong your password is and how long it would take to crack.')
page('hash-generator', 'hash', 'security', '#️⃣', 'Hash Generator', 'Generate SHA-256, SHA-1, SHA-512, MD5 and CRC32 hashes of text.')
fam('hashfam', '{a} Hash Generator', 'Generate the {a} hash of any text instantly.')
for a in ['MD5', 'SHA-1', 'SHA-256', 'SHA-512', 'CRC32']:
    page(f'{a.lower().replace("-", "")}-generator', 'hash', 'security', '#️⃣', fam='hashfam', vars={'a': a}, params={'set': {'algo': a}})
page('hmac-generator', 'hmac', 'security', '🔏', 'HMAC Generator', 'Create HMAC-SHA256 / SHA1 / SHA512 signatures with a secret key.')
page('bcrypt-generator', 'bcrypt', 'security', '🧂', 'Bcrypt Hash Generator & Checker', 'Hash passwords with bcrypt or verify a password against a hash.')
page('encrypt-text', 'aes', 'security', '🔒', 'Encrypt / Decrypt Text (AES)', 'Encrypt text with a password using AES-256-GCM.')
page('encrypt-file', 'fileenc', 'security', '🔐', 'Encrypt / Decrypt Files', 'Lock any file with a password using AES-256 encryption.')
page('file-checksum', 'checksum', 'security', '🧮', 'File Checksum (MD5 / SHA-256)', 'Calculate MD5, SHA-1, SHA-256 and SHA-512 checksums of files.')
page('uuid-generator', 'uuid', 'dev', '🆔', 'UUID / GUID Generator', 'Generate random UUID v4 or time-ordered v7 identifiers.')
page('random-string-generator', 'randstr', 'dev', '🔡', 'Random String Generator', 'Generate random strings, tokens and API keys.')
page('totp-generator', 'totp', 'security', '⏲️', '2FA / TOTP Code Generator', 'Generate time-based one-time passwords from a secret key.')

# ============================ DESIGN ============================
page('css-gradient-generator', 'gradient', 'design', '🌈', 'CSS Gradient Generator', 'Create linear, radial and conic CSS gradients with live preview.')
page('box-shadow-generator', 'boxshadow', 'design', '🔳', 'CSS Box Shadow Generator', 'Design box shadows visually and copy the CSS.')
page('text-shadow-generator', 'textshadow', 'design', '🅰️', 'CSS Text Shadow Generator', 'Create text-shadow effects with live preview.')
page('border-radius-generator', 'radius', 'design', '▢', 'Border Radius Generator', 'Shape rounded corners visually and copy the CSS.')
page('glassmorphism-generator', 'glass', 'design', '🪟', 'Glassmorphism Generator', 'Generate frosted-glass CSS with blur and transparency.')
page('neumorphism-generator', 'neumorph', 'design', '🫧', 'Neumorphism Generator', 'Soft UI shadows: flat, pressed, convex and concave.')
page('css-button-generator', 'cssbutton', 'design', '🔘', 'CSS Button Generator', 'Design a button and copy ready-to-use CSS.')
page('cubic-bezier-generator', 'cubic', 'design', '〰️', 'Cubic Bezier Easing Generator', 'Create custom CSS easing curves and preview the motion.')
page('clip-path-generator', 'clippath', 'design', '✂️', 'CSS Clip-path Generator', 'Clip elements into triangles, stars, hexagons and more.')
page('svg-wave-generator', 'svgwave', 'design', '🌊', 'SVG Wave Generator', 'Create smooth wave section dividers as SVG.')
page('svg-blob-generator', 'svgblob', 'design', '🫧', 'SVG Blob Generator', 'Generate random organic blob shapes in SVG.')
page('color-palette-generator', 'palette', 'design', '🎨', 'Color Palette Generator', 'Generate harmonious color palettes and export them as CSS.')
page('color-converter', 'colorconv', 'design', '🔄', 'Color Converter (HEX / RGB / HSL / CMYK)', 'Convert colors between HEX, RGB, HSL, HSV and CMYK.')
fam('colorpair', '{a} to {b}', 'Convert {a} color codes to {b} instantly.')
for a, b in [('HEX', 'RGB'), ('RGB', 'HEX'), ('HEX', 'HSL'), ('RGB', 'CMYK')]:
    page(f'{a.lower()}-to-{b.lower()}', 'colorconv', 'design', '🎨', fam='colorpair', vars={'a': a, 'b': b}, params={'set': {'v': '#5F7FFF' if a == 'HEX' else 'rgb(95, 127, 255)'}})
page('contrast-checker', 'contrast', 'design', '🌗', 'Color Contrast Checker (WCAG)', 'Check text/background contrast against WCAG AA and AAA.')
page('color-shades-generator', 'shades', 'design', '🎚️', 'Color Shades & Tints Generator', 'Generate a full 50–950 color scale, tints and shades.')
page('px-to-rem', 'pxrem', 'design', '📏', 'PX to REM Converter', 'Convert pixels to rem, em, pt and percent.')
page('rem-to-px', 'pxrem', 'design', '📏', 'REM to PX Converter', 'Convert rem values back to pixels.', params={'set': {'mode': 'r2p', 'v': 1.5}})
page('aspect-ratio-calculator', 'aspect', 'design', '🖥️', 'Aspect Ratio Calculator', 'Calculate aspect ratios and resize dimensions proportionally.')
page('color-picker-from-image', 'imgcolor', 'design', '💧', 'Color Picker from Image', 'Pick any color from an image and extract its main palette.')
page('color-blindness-simulator', 'colorblind', 'design', '👁️', 'Color Blindness Simulator', 'See how images look with protanopia, deuteranopia and more.')

# ============================ UTILITIES ============================
page('qr-code-generator', 'qr', 'qr', '🔳', 'QR Code Generator', 'Create QR codes for links, Wi-Fi, WhatsApp, contacts and more — with colors and logo.')
fam('qrfam', '{a} QR Code Generator', 'Create a free, permanent QR code for {a} — download PNG or SVG.')
for slug, a, t in [('wifi-qr-code', '@w.wifi', 'wifi'), ('whatsapp-qr-code', '@w.whatsapp', 'wa'), ('url-qr-code', '@w.link', 'url'), ('vcard-qr-code', '@w.vcard', 'vcard'),
                   ('email-qr-code', '@w.email', 'email'), ('sms-qr-code', '@w.sms', 'sms'), ('location-qr-code', '@w.location', 'geo'), ('text-qr-code', '@w.text', 'text'), ('event-qr-code', '@w.event', 'event'), ('phone-qr-code', '@w.phone', 'phone')]:
    page(slug + '-generator', 'qr', 'qr', '🔳', fam='qrfam', vars={'a': a}, params={'set': {'type': t}})
for k, v in [('wifi', 'Wi-Fi'), ('whatsapp', 'WhatsApp'), ('link', 'Website Link'), ('vcard', 'Contact (vCard)'), ('email', 'Email'), ('sms', 'SMS'), ('location', 'Location'), ('text', 'Text'), ('event', 'Calendar Event'), ('phone', 'Phone Number')]:
    word('w.' + k, v)
page('qr-code-scanner', 'qrread', 'qr', '📷', 'QR Code & Barcode Scanner', 'Scan QR codes and barcodes from an image or your camera.')
page('barcode-generator', 'barcode', 'utilities', '▥', 'Barcode Generator', 'Create EAN-13, UPC, Code 128, Code 39 and more as PNG or SVG.')
fam('bcfam', '{a} Barcode Generator', 'Generate {a} barcodes and download them as PNG or SVG.')
for slug, a, v in [('ean-13', 'EAN-13', '5901234123457'), ('upc', 'UPC-A', '123456789999'), ('code-128', 'Code 128', 'ABC-123'), ('code-39', 'Code 39', 'ABC123'), ('ean-8', 'EAN-8', '96385074')]:
    page(f'{slug}-barcode-generator', 'barcode', 'utilities', '▥', fam='bcfam', vars={'a': a}, params={'set': {'fmt': a.replace('-', '').replace(' ', '').replace('UPCA', 'UPC').upper(), 'v': v}})
page('word-counter', 'wordcount', 'text', '🔤', 'Word & Character Counter', 'Count words, characters, sentences and reading time, with social media limits.')
page('character-counter', 'wordcount', 'text', '🔡', 'Character Counter', 'Count characters with and without spaces, live as you type.')
page('text-compare', 'diff', 'text', '🆚', 'Text Compare (Diff Checker)', 'Compare two texts and highlight every difference.')
page('regex-tester', 'regex', 'dev', '🧪', 'Regex Tester', 'Test regular expressions with live highlighting and groups.')
page('cron-expression-generator', 'cron', 'dev', '⏰', 'Cron Expression Explainer', 'Translate cron expressions into plain language and see next run times.')
page('chmod-calculator', 'chmod', 'dev', '🐧', 'Chmod Calculator', 'Convert Linux file permissions between numeric (755) and symbolic (rwxr-xr-x).')
page('lorem-ipsum-generator', 'lorem', 'text', '📄', 'Lorem Ipsum Generator', 'Generate placeholder text in Latin, Arabic, Persian or English.')
page('arabic-lorem-ipsum', 'lorem', 'language', '📄', 'Arabic Lorem Ipsum', 'Generate Arabic placeholder text for designs and mockups.', params={'set': {}})
page('fancy-text-generator', 'fancy', 'social', '✨', 'Fancy Text Generator', 'Turn text into 𝐛𝐨𝐥𝐝, 𝓈𝒸𝓇𝒾𝓅𝓉, 🅱🅾🆇🅴🅳 and other Unicode styles for bios and posts.')
page('bold-text-generator', 'fancy', 'social', '𝐁', 'Bold Text Generator', 'Make 𝐛𝐨𝐥𝐝 text you can paste into Instagram, X and Facebook.')
page('text-to-speech', 'tts', 'utilities', '🔊', 'Text to Speech', 'Read any text aloud in many languages with your device voices.')
page('speech-to-text', 'stt', 'utilities', '🎙️', 'Speech to Text (Dictation)', 'Type with your voice in Arabic, English and many other languages.')
page('stopwatch', 'stopwatch', 'utilities', '⏱️', 'Online Stopwatch', 'Accurate stopwatch with lap times.')
page('countdown-timer', 'timer', 'utilities', '⏲️', 'Countdown Timer', 'Set a timer with sound and notification.')
fam('timerfam', '{a} Minute Timer', 'Start a {a}-minute countdown timer with an alarm.')
for m in [1, 2, 3, 5, 10, 15, 20, 30, 45, 60]:
    page(f'{m}-minute-timer', 'timer', 'utilities', '⏲️', fam='timerfam', vars={'a': m}, params={'set': {'m': m}})
page('pomodoro-timer', 'pomodoro', 'utilities', '🍅', 'Pomodoro Timer', 'Focus in 25-minute sessions with short and long breaks.')
page('time-zone-converter', 'tzconv', 'convert', '🌍', 'Time Zone Converter & World Clock', 'Convert times between cities and see world time at a glance.')
page('online-notepad', 'notepad', 'utilities', '🗒️', 'Online Notepad', 'A simple notepad that saves automatically in your browser.')
page('typing-speed-test', 'typing', 'utilities', '⌨️', 'Typing Speed Test', 'Measure your typing speed (WPM) and accuracy in 9 languages.')
page('dice-roller', 'dice', 'utilities', '🎲', 'Dice Roller', 'Roll one or more dice (D4–D100) online.')
page('coin-flip', 'dice', 'utilities', '🪙', 'Flip a Coin', 'Heads or tails? Flip a fair virtual coin.', params={'set': {'mode': 'coin'}})
page('wheel-spinner', 'picker', 'utilities', '🎡', 'Wheel Spinner (Random Picker)', 'Spin a wheel to pick a random name or item.')
page('team-generator', 'teams', 'utilities', '👥', 'Random Team Generator', 'Split a list of names into random teams.')
page('tally-counter', 'counter', 'utilities', '🔢', 'Tally Counter', 'A simple click counter that remembers its value.')
page('what-is-my-screen-resolution', 'deviceinfo', 'utilities', '🖥️', 'My Screen Resolution & Browser Info', 'See your screen resolution, browser, OS, language and more.')
page('keyboard-tester', 'keytest', 'utilities', '⌨️', 'Keyboard Tester', 'Test every key on your keyboard and see key codes.')
page('mic-test', 'mictest', 'utilities', '🎙️', 'Microphone Test', 'Check that your microphone works and hear a playback.')
page('webcam-test', 'camtest', 'utilities', '📷', 'Webcam Test', 'Test your camera, see its resolution and take a photo.')
page('utm-builder', 'utm', 'dev', '📈', 'UTM Link Builder', 'Add UTM campaign tracking parameters to any URL.')
page('meta-tag-generator', 'metatags', 'dev', '🏷️', 'Meta Tag & Open Graph Generator', 'Generate SEO, Open Graph and Twitter card tags with preview.')
page('robots-txt-generator', 'robots', 'dev', '🤖', 'Robots.txt Generator', 'Create a robots.txt file, with an option to block AI crawlers.')
page('whatsapp-link-generator', 'walink', 'social', '💬', 'WhatsApp Link Generator', 'Create a wa.me click-to-chat link with a pre-filled message.')
page('mailto-link-generator', 'mailto', 'dev', '📧', 'Mailto Link Generator', 'Build mailto: links with subject, body, CC and BCC.')
page('youtube-thumbnail-downloader', 'ytthumb', 'social', '▶️', 'YouTube Thumbnail Downloader', 'Get YouTube video thumbnails in HD, SD and other sizes.')
page('favicon-generator', 'favicon', 'images', '⭐', 'Favicon Generator', 'Create favicon.ico and app icons in all sizes from an image or text.')
page('emoji-favicon', 'favicon', 'design', '😀', 'Emoji / Text Favicon Maker', 'Make a favicon from an emoji or letters with your colors.', params={'set': {'mode': 'txt'}})
page('image-to-base64', 'imgb64', 'images', '🧬', 'Image to Base64', 'Convert images to Base64 Data URIs for HTML and CSS.')
page('base64-to-image', 'imgb64', 'images', '🖼️', 'Base64 to Image', 'Turn a Base64 string back into a downloadable image.', params={'set': {'mode': 'dec'}})
page('merge-images', 'mergeimg', 'images', '🧩', 'Merge Images', 'Combine images side by side, stacked or in a grid.')
page('photo-collage-maker', 'mergeimg', 'images', '▦', 'Photo Collage Maker', 'Create a square-grid collage from several photos.', params={'set': {'dir': 'g'}})
page('placeholder-image-generator', 'placeholder', 'images', '⬜', 'Placeholder Image Generator', 'Create placeholder images of any size, color and text.')
page('image-compare', 'imgcompare', 'images', '🆚', 'Compare Two Images', 'Compare images with a before/after slider and highlight differences.')
page('exif-viewer', 'exifview', 'images', '🔎', 'EXIF Viewer (Photo Metadata)', 'See camera, lens, date and GPS location hidden in photos.')
page('http-status-codes', 'httpstatus', 'dev', '🌐', 'HTTP Status Codes List', 'Searchable list of HTTP status codes and their meaning.')
page('ascii-table', 'asciitable', 'dev', '🔣', 'ASCII Table', 'ASCII codes in decimal, hex, octal and binary.')
page('user-agent-parser', 'uaparse', 'dev', '🕵️', 'User Agent Parser', 'Detect browser, OS and device from a user agent string.')

# ============================ MEDIA ============================
page('video-converter', 'vconvert', 'media', '🎬', 'Video Converter', 'Convert videos to MP4, WEBM, MOV, MKV or AVI in your browser.')
fam('vconv', '{a} to {b}', 'Convert {a} videos to {b} without uploading them.')
for a, b in [('MOV', 'MP4'), ('MKV', 'MP4'), ('AVI', 'MP4'), ('WEBM', 'MP4'), ('MP4', 'WEBM'), ('WMV', 'MP4'), ('FLV', 'MP4'), ('3GP', 'MP4'), ('MP4', 'MOV'), ('M4V', 'MP4')]:
    page(f'{a.lower()}-to-{b.lower()}', 'vconvert', 'media', '🎬', fam='vconv', vars={'a': a, 'b': b}, params={'set': {'fmt': b.lower()}})
page('audio-converter', 'aconvert', 'media', '🎵', 'Audio Converter', 'Convert audio to MP3, WAV, M4A, OGG, OPUS, FLAC or AAC.')
fam('aconv', '{a} to {b}', 'Convert {a} audio files to {b} right in your browser.')
for a, b in [('WAV', 'MP3'), ('M4A', 'MP3'), ('OGG', 'MP3'), ('FLAC', 'MP3'), ('MP3', 'WAV'), ('AAC', 'MP3'), ('OPUS', 'MP3'), ('WMA', 'MP3'), ('MP3', 'M4A'), ('MP3', 'OGG'), ('WEBM', 'MP3'), ('AMR', 'MP3')]:
    page(f'{a.lower()}-to-{b.lower()}', 'aconvert', 'media', '🎵', fam='aconv', vars={'a': a, 'b': b}, params={'set': {'fmt': b.lower()}})
page('video-to-mp3', 'mextract', 'media', '🎧', 'Video to MP3 (Extract Audio)', 'Extract the soundtrack from any video as MP3, WAV or M4A.')
page('mp4-to-mp3', 'mextract', 'media', '🎧', 'MP4 to MP3', 'Convert MP4 videos to MP3 audio.')
page('compress-video', 'vcompress', 'media', '🗜️', 'Compress Video', 'Reduce video file size for WhatsApp, email or upload.')
page('trim-video', 'mtrim', 'media', '✂️', 'Trim Video', 'Cut the start and end of a video.')
page('trim-audio', 'mtrim', 'media', '✂️', 'Trim Audio / MP3 Cutter', 'Cut audio files and make ringtones.')
page('mute-video', 'vmute', 'media', '🔇', 'Mute Video (Remove Audio)', 'Remove the sound from a video instantly.')
page('change-video-speed', 'vspeed', 'media', '⏩', 'Change Video Speed', 'Speed up or slow down videos (0.25× to 4×).')
page('change-audio-speed', 'vspeed', 'media', '⏩', 'Change Audio Speed', 'Make audio faster or slower without changing pitch.')
page('rotate-video', 'vrotate', 'media', '🔃', 'Rotate / Flip Video', 'Rotate videos 90° or 180° or mirror them.')
page('resize-video', 'vresize', 'media', '📐', 'Resize Video', 'Change video resolution or fit it to 9:16, 1:1 or 16:9.')
page('video-to-gif', 'v2gif', 'media', '🎞️', 'Video to GIF', 'Turn a video clip into a high-quality animated GIF.')
page('gif-to-mp4', 'gif2mp4', 'media', '🔄', 'GIF to MP4', 'Convert animated GIFs into small MP4 videos.')
page('volume-booster', 'volume', 'media', '🔊', 'Volume Booster', 'Make audio or video louder, or normalize the loudness.')
page('reverse-video', 'vreverse', 'media', '⏪', 'Reverse Video / Audio', 'Play videos or audio backwards.')
page('video-frame-extractor', 'vframe', 'media', '📸', 'Extract Frame from Video', 'Save any moment of a video as a JPG or PNG image.')
page('screen-recorder', 'screenrec', 'media', '🖥️', 'Screen Recorder', 'Record your screen, window or tab with audio — no install.')
page('voice-recorder', 'voicerec', 'media', '🎙️', 'Voice Recorder', 'Record audio from your microphone and download it.')
page('webcam-recorder', 'camrec', 'media', '📹', 'Webcam Recorder', 'Record video from your webcam with sound.')
page('tone-generator', 'tone', 'media', '🔉', 'Tone Generator', 'Play a sine, square, sawtooth or triangle tone at any frequency.')
page('metronome', 'metronome', 'media', '🥁', 'Online Metronome', 'Keep time with an accurate metronome and tap tempo.')
page('white-noise-generator', 'noise', 'media', '🌫️', 'White / Pink / Brown Noise', 'Play relaxing noise to focus or sleep, with a timer.')
page('bpm-counter', 'bpmtap', 'media', '👆', 'BPM Tap Counter', 'Tap along to find the tempo of any song.')

# ---- more popular conversions & social helpers
for cat, a, b in [('length','m','cm'),('length','cm','m'),('length','km','m'),('length','nmi','km'),('length','yd','m'),('weight','g','kg'),('weight','kg','g'),('weight','t','kg'),('weight','tola','g'),
                  ('volume','ml','l'),('volume','l','ml'),('volume','tsp','ml'),('volume','tbsp','ml'),('volume','m3','l'),('area','cm2','m2'),('area','m2','dunam'),('area','feddan','m2'),
                  ('time','min','s'),('time','wk','d'),('data','TB','GB'),('data','B','KB'),('data','Mb','MB'),('pressure','atm','pa'),('energy','j','cal'),('speed','mps','mph')]:
    slug = 'megabit-to-megabyte' if (a, b) == ('Mb', 'MB') else f'{a.lower()}-to-{b.lower()}'
    page(slug, 'units', 'convert', '🔁', fam='upair', vars={'a': f'@units.u_{cat}_{a}', 'b': f'@units.u_{cat}_{b}', 'x': a, 'y': b}, params={'set': {'cat': cat, 'from': a, 'to': b}})
page('twitter-character-counter', 'wordcount', 'social', '🐦', 'X / Twitter Character Counter', 'Count characters for posts on X (Twitter) and other social networks.')
page('instagram-fonts', 'fancy', 'social', '📸', 'Instagram Fonts Generator', 'Stylish fonts for your Instagram bio and captions — copy and paste.')
page('text-art-symbols', 'fancy', 'social', '꧁', 'Stylish Name & Text Symbols', 'Decorate names and nicknames with Unicode styles and symbols for games and profiles.')
