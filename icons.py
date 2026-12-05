"""Vector icon assignment (Tabler Icons, MIT). Every page gets an icon by: slug override → engine (+params) → category."""

CAT = {
    'qr': 'qrcode', 'images': 'photo', 'pdf': 'file-type-pdf', 'text': 'text-size', 'dev': 'code', 'convert': 'arrows-exchange',
    'calc': 'calculator', 'security': 'shield-lock', 'design': 'palette', 'media': 'movie', 'utilities': 'tool',
    'social': 'share', 'language': 'language', 'all': 'layout-grid',
}

ENGINE = {
    # images
    'compress': 'file-zip', 'convert': 'photo-share', 'resize': 'resize', 'fitsize': 'device-mobile', 'border': 'border-outer',
    'rotate': 'rotate-clockwise', 'crop': 'crop', 'round': 'circle-dashed', 'filters': 'adjustments-horizontal', 'pixelate': 'grid-dots',
    'watermark': 'droplet', 'meme': 'mood-happy', 'exif': 'map-pin-off', 'svgraster': 'vector', 'transparent': 'wand',
    'gridsplit': 'layout-grid', 'ascii': 'typography', 'imgcolor': 'color-picker', 'colorblind': 'eye', 'mergeimg': 'layout-columns',
    'placeholder': 'photo-scan', 'imgcompare': 'git-compare', 'exifview': 'info-square-rounded', 'imgb64': 'photo-code', 'favicon': 'app-window',
    # text
    'case': 'letter-case', 'dedupe': 'copy-off', 'sortlines': 'sort-ascending-letters', 'clean': 'clear-formatting', 'removechars': 'eraser',
    'reverse': 'arrows-left-right', 'findreplace': 'replace', 'linenum': 'list-numbers', 'affix': 'indent-increase', 'joinsplit': 'arrows-join',
    'repeat': 'repeat', 'wrap': 'text-wrap', 'striphtml': 'code-off', 'extract': 'filter', 'upside': 'arrows-vertical', 'morse': 'antenna-bars-5',
    'nato': 'microphone-2', 'caesar': 'lock-code', 'accents': 'abc', 'wordfreq': 'chart-bar', 'tashkeel': 'alphabet-arabic', 'digits': 'numbers',
    'keyboard': 'keyboard', 'wordcount': 'text-recognition', 'diff': 'git-compare', 'lorem': 'align-left-justified', 'fancy': 'sparkles',
    # dev
    'json': 'braces', 'base64': 'binary', 'base32': 'binary', 'urlenc': 'link', 'htmlent': 'ampersand', 'jsoncsv': 'table-export',
    'yaml': 'file-code', 'xml': 'file-type-xml', 'json2xml': 'file-type-xml', 'beautify': 'code-dots', 'sqlfmt': 'database', 'md2html': 'markdown',
    'html2md': 'markdown', 'textbin': 'binary-tree', 'slug': 'link', 'jwt': 'key', 'unicodeesc': 'alphabet-latin', 'jsonesc': 'quote',
    'querystr': 'question-mark', 'htmlprev': 'browser', 'csvtable': 'table', 'regex': 'regex', 'cron': 'clock-cog', 'chmod': 'lock-access',
    'uuid': 'fingerprint', 'httpstatus': 'server', 'asciitable': 'table-options', 'uaparse': 'device-desktop-search', 'robots': 'robot',
    'metatags': 'tags',
    # pdf
    'pdfmerge': 'files', 'pdfsplit': 'cut', 'pdfrotate': 'rotate-2', 'pdfdelete': 'file-x', 'pdforder': 'arrows-sort', 'pdfnumbers': 'list-numbers',
    'pdfheader': 'layout-navbar', 'pdfwatermark': 'droplet', 'pdfmeta': 'file-info', 'pdfresize': 'dimensions', 'pdfnup': 'layout-grid',
    'pdfblank': 'file-plus', 'pdfunlock': 'lock-open', 'pdf2img': 'photo-down', 'pdf2text': 'file-text', 'pdfraster': 'file-zip',
    'pdfinfo': 'file-search', 'img2pdf': 'file-type-pdf', 'text2pdf': 'file-text', 'pdfsign': 'signature',
    # convert
    'units': 'ruler-measure', 'numbase': 'number', 'roman': 'building-monument', 'num2words': 'writing', 'hijri': 'moon',
    'timestamp': 'clock-code', 'tzconv': 'world-pin',
    # calc
    'percent': 'percentage', 'discount': 'discount', 'vat': 'receipt-tax', 'tip': 'tip-jar', 'loan': 'building-bank', 'compound': 'trending-up',
    'simpleint': 'coins', 'savings': 'pig-money', 'roi': 'chart-arrows-vertical', 'margin': 'chart-pie', 'breakeven': 'scale',
    'cagr': 'chart-line', 'salary': 'cash', 'unitprice': 'shopping-cart', 'fuelcost': 'gas-station', 'electricity': 'bolt', 'zakat': 'building-mosque',
    'bmi': 'scale', 'bmr': 'flame', 'bodyfat': 'body-scan', 'idealweight': 'man', 'water': 'droplet-half-2', 'pregnancy': 'baby-carriage',
    'ovulation': 'flower', 'sleep': 'zzz', 'age': 'cake', 'datediff': 'calendar-stats', 'adddays': 'calendar-plus', 'weekday': 'calendar-week',
    'countdown': 'hourglass', 'timecalc': 'clock-plus', 'stats': 'chart-histogram', 'average': 'math-avg', 'gpa': 'school', 'gcdlcm': 'math-function',
    'prime': 'math-symbols', 'quadratic': 'math-x-plus-y', 'ratio': 'math-xy', 'fraction': 'math-x-divide-y', 'shapes': 'shape',
    # security
    'random': 'dice-5', 'password': 'password', 'passphrase': 'text-plus', 'pwcheck': 'shield-check', 'hash': 'hash', 'hmac': 'key',
    'bcrypt': 'lock-password', 'aes': 'lock', 'fileenc': 'file-lock', 'checksum': 'file-certificate', 'randstr': 'cursor-text', 'totp': 'device-mobile-code',
    # design
    'gradient': 'color-swatch', 'boxshadow': 'shadow', 'textshadow': 'typography', 'radius': 'border-radius', 'glass': 'blur',
    'neumorph': 'square-rounded', 'cssbutton': 'click', 'cubic': 'vector-bezier-2', 'clippath': 'shape-2', 'svgwave': 'wave-sine',
    'svgblob': 'blob', 'palette': 'palette', 'colorconv': 'color-filter', 'contrast': 'contrast', 'shades': 'brightness-half',
    'pxrem': 'ruler-2', 'aspect': 'aspect-ratio',
    # utilities
    'qr': 'qrcode', 'qrread': 'scan', 'barcode': 'barcode', 'stopwatch': 'stopwatch', 'timer': 'alarm', 'pomodoro': 'clock-play',
    'notepad': 'notes', 'typing': 'keyboard', 'dice': 'dice-5', 'picker': 'wheel', 'teams': 'users-group', 'counter': 'tallymarks',
    'deviceinfo': 'device-desktop-analytics', 'keytest': 'keyboard', 'mictest': 'microphone', 'camtest': 'camera', 'tts': 'speakerphone',
    'stt': 'microphone-2',
    # social
    'utm': 'link-plus', 'walink': 'message-circle', 'mailto': 'mail', 'ytthumb': 'photo-video',
    # media
    'vconvert': 'video', 'aconvert': 'music', 'mextract': 'file-music', 'vcompress': 'file-zip', 'mtrim': 'cut', 'vmute': 'volume-off',
    'vspeed': 'player-track-next', 'vrotate': 'rotate-clockwise-2', 'vresize': 'aspect-ratio', 'v2gif': 'gif', 'gif2mp4': 'video-plus',
    'volume': 'volume', 'vreverse': 'player-track-prev', 'vframe': 'camera', 'screenrec': 'screen-share', 'voicerec': 'microphone',
    'camrec': 'video', 'tone': 'wave-sine', 'metronome': 'metronome', 'noise': 'headphones', 'bpmtap': 'hand-finger',
}

UNITS = {'length': 'ruler-measure', 'weight': 'weight', 'volume': 'bucket', 'area': 'square', 'data': 'database', 'speed': 'gauge',
         'temperature': 'temperature', 'time': 'clock', 'energy': 'bolt', 'pressure': 'gauge', 'fuel': 'gas-station', 'power': 'plug',
         'angle': 'angle', 'speeddata': 'wifi', 'torque': 'settings', 'frequency': 'wave-square', 'force': 'arrow-big-right-lines', 'cooking': 'tools-kitchen-2'}

SLUG = {
    'wifi-qr-code-generator': 'wifi', 'whatsapp-qr-code-generator': 'message-circle', 'url-qr-code-generator': 'link', 'vcard-qr-code-generator': 'id',
    'email-qr-code-generator': 'mail', 'sms-qr-code-generator': 'message', 'location-qr-code-generator': 'map-pin', 'text-qr-code-generator': 'align-left',
    'event-qr-code-generator': 'calendar-event', 'phone-qr-code-generator': 'phone', 'qr-code-scanner': 'scan',
    'image-to-ascii': 'typography', 'remove-white-background': 'wand', 'make-color-transparent': 'color-picker-off',
    'remove-exif': 'map-pin-off', 'square-image': 'square', 'passport-photo': 'id-badge-2', 'photo-editor': 'adjustments',
    'flip-image': 'flip-vertical', 'upscale-image': 'arrows-maximize', 'photo-collage-maker': 'layout-board', 'instagram-grid-maker': 'grid-3x3',
    'crop-image-circle': 'circle', 'crop-image-square': 'square', 'social-media-image-resizer': 'device-mobile',
    'extract-emails': 'mail', 'extract-urls': 'link', 'extract-phone-numbers': 'phone', 'extract-hashtags': 'hash', 'extract-numbers': 'numbers',
    'gregorian-to-hijri': 'moon', 'hijri-to-gregorian': 'calendar', 'tafqeet': 'writing-sign', 'amount-in-words-cheque': 'writing-sign',
    'coin-flip': 'coin', 'lottery-number-generator': 'ticket', 'wheel-spinner': 'wheel', 'random-number-generator': 'dice-5',
    'bulk-password-generator': 'list-details', 'memorable-password-generator': 'bulb', 'pin-generator': 'grid-pattern', 'wifi-password-generator': 'wifi',
    'grayscale-pdf': 'file-type-pdf', 'compress-pdf': 'file-zip', 'crop-pdf': 'crop', 'pdf-odd-even-pages': 'files', 'reverse-pdf': 'arrows-sort',
    'extract-pdf-pages': 'file-export', 'what-is-my-screen-resolution': 'device-desktop', 'twitter-character-counter': 'message-circle',
    'character-counter': 'letter-case', 'instagram-fonts': 'sparkles', 'bold-text-generator': 'bold', 'text-art-symbols': 'star',
    'emoji-favicon': 'mood-smile', 'online-notepad': 'notes', 'video-to-mp3': 'file-music', 'mp4-to-mp3': 'file-music',
    'circle-area-calculator': 'circle', 'cylinder-volume-calculator': 'cylinder', 'what-percent-calculator': 'percentage',
    'percentage-change-calculator': 'trending-up', 'mortgage-calculator': 'home-dollar', 'car-loan-calculator': 'car', 'personal-loan-calculator': 'credit-card',
    'investment-calculator': 'chart-line', 'weighted-average-calculator': 'math-avg', 'standard-deviation-calculator': 'chart-bar',
    'business-days-calculator': 'briefcase', 'work-hours-calculator': 'clock-hour-4', 'markup-calculator': 'tag', 'profit-margin-calculator': 'chart-pie',
    'countdown-timer': 'alarm', 'russian-keyboard-fixer': 'keyboard', 'persian-keyboard-fixer': 'keyboard', 'persian-numbers-converter': 'numbers',
    'arabic-lorem-ipsum': 'align-right', 'html-minifier': 'arrows-minimize', 'json-minifier': 'arrows-minimize', 'css-formatter': 'file-type-css',
    'javascript-formatter': 'file-type-js', 'html-formatter': 'file-type-html', 'xml-formatter': 'file-type-xml', 'yaml-to-json': 'braces',
    'json-to-yaml': 'file-code', 'json-to-csv': 'table-export', 'csv-to-json': 'table-import', 'file-checksum': 'file-certificate',
}


def icon_for(p):
    s = p['slug']
    if s in SLUG: return SLUG[s]
    e = p['engine']
    if e == 'units':
        c = (p.get('params') or {}).get('set', {}).get('cat')
        if c in UNITS: return UNITS[c]
    if e in ENGINE: return ENGINE[e]
    return CAT.get(p['cat'], 'tool')
