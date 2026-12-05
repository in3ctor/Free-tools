"""Helpers to generate engines with i18n placeholders.
Labels: plain English text -> registered as engine string with an auto key; text starting with '=' is literal (not translated)."""
import json, os, re
ENG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'engines')

def kk(v):
    return ''.join(c if c.isalnum() and c.isascii() else f'x{ord(c):x}' for c in v)[:40]

class E:
    """Collects English strings for one engine."""
    def __init__(self, name):
        self.name = name; self.en = {}
    def s(self, key, text):
        if text.startswith('='): return text[1:]
        self.en[key] = text; return '{{' + key + '}}'
    # ---- widgets
    def seg(self, name, items, default=None):
        default = default if default is not None else items[0][0]
        btns = ''.join('<button type="button" data-v="%s"%s>%s</button>' % (v, ' class="active"' if v == default else '', self.s(f'{name}_{kk(v)}', l)) for v, l in items)
        return f'<div class="seg" data-seg="{name}">{btns}</div>'
    def chk(self, name, label, on=False):
        return f'<label class="check" style="margin-bottom:10px"><input type="checkbox" data-opt="{name}"{" checked" if on else ""}> {self.s("o_" + name, label)}</label>'
    def rng(self, name, label, mn, mx, val, step=1, unit=''):
        return f'<div class="field"><label>{self.s("o_" + name, label)}: <b data-val="{name}">{val}</b>{unit}</label><input type="range" data-opt="{name}" min="{mn}" max="{mx}" step="{step}" value="{val}"></div>'
    def num(self, name, label, val='', extra=''):
        return f'<div class="field"><label>{self.s("o_" + name, label)}</label><input type="number" data-opt="{name}" value="{val}" {extra}></div>'
    def txt(self, name, label, val='', extra=''):
        return f'<div class="field"><label>{self.s("o_" + name, label)}</label><input type="text" data-opt="{name}" value="{val}" {extra}></div>'
    def color(self, name, label, val='#ffffff'):
        return f'<div class="field"><label>{self.s("o_" + name, label)}</label><input type="color" data-opt="{name}" value="{val}"></div>'
    def sel(self, name, label, items, default=None):
        o = ''.join('<option value="%s"%s>%s</option>' % (v, ' selected' if v == default else '', self.s(f'{name}_{kk(v)}', l)) for v, l in items)
        return f'<div class="field"><label>{self.s("o_" + name, label)}</label><select data-opt="{name}">{o}</select></div>'
    def write(self, body, **meta):
        meta['en'] = self.en
        with open(os.path.join(ENG_DIR, self.name + '.html'), 'w', encoding='utf-8') as f:
            f.write('<!--' + json.dumps(meta, ensure_ascii=False, indent=0) + '-->\n' + body)

def row(*xs): return '<div class="row">' + ''.join(xs) + '</div>'
def show(cond, html): return f'<div data-show="{cond}">{html}</div>'
