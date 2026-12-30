#!/usr/bin/env python3
"""Draws the printable keymap card from a read-keymap.py dump.
usage: make-card.py <dump.txt> <font-dir> <out.html>
Then print the HTML to PDF from Chromium. The font folder needs archivo.ttf (github.com/google/fonts, ofl/archivo)
and routed-gothic-wide.ttf (github.com/dse/routed-gothic)."""
import base64, html, re, sys

dump, fonts, out = open(sys.argv[1]).read(), sys.argv[2], sys.argv[3]
KM = {}
for l, body in re.findall(r'^layer (\d+)\n((?:  .*\n)+)', dump, re.M):
    for r, row in enumerate(body.strip('\n').split('\n')):
        for c, v in enumerate(row.split()): KM[int(l), r, c] = int(v, 16)

INK, PAPER = '#25282d', '#ffffff'
CREAM, CHAR, TAN, NAVY, RED, MAROON, YEL, WHITE = '#f3ede1', '#33363c', '#b9a08a', '#24506b', '#a2323a', '#6e3a3a', '#f5b02a', '#fbfaf8'
FN, PG = '#1c7059', '#74306a'
FN_T, PG_T = '#dcefe8', '#f0e0ed'
GHOST, GHOST_T = '#d3d6d9', '#7f868d'

# Key centres in key units, left half; the right half mirrors them.
COLY = [.42, .42, .15, 0, .13, .25]
W = 13.9
def geometry():
    g = {}
    for r in range(4):
        for c in range(6):
            g[r, c] = (c, r + COLY[c], 0, 1)
            g[r + 5, 6 - c] = (W - c, r + COLY[c], 0, 1)
    for r, y in ((1, .85), (2, 1.85)):
        g[r, 6] = (6.04, y, 0, 1)
        g[r + 5, 0] = (W - 6.04, y, 0, 1)
    for c, (x, y, a, h) in {3: (3.62, 4.36, 0, 1), 4: (4.72, 4.43, 8, 1), 5: (6.0, 4.62, 25, 1.5)}.items():
        g[4, c] = (x, y, a, h)
        g[9, 6 - c] = (W - x, y, -a, h)
    return g
G = geometry()
KNOBS = {'L': (6.1, 2.93), 'R': (W - 6.1, 2.93)}

# (cap legend, shifted legend, cap colour, legend colour, caption, expected keycode)
B = {}
def key(pos, leg, code, sh='', cap=CREAM, col=INK, note='', dot=None): B[pos] = (leg, sh, cap, col, note, code, dot)
key((0,0), 'Esc', 0x29, cap=TAN)
for i, s in enumerate('!@#$%'): key((0,i+1), str(i+1), 0x1E+i, s)
for i, (n, s) in enumerate(zip('67890', '^&*()')): key((5,i+1), n, 0x23+i, s)
key((5,6), 'Delete', 0x2A, cap=CHAR, col='#fff', note='backspace')
key((1,0), '@right', 0x2B, cap=NAVY, col='#fff', note='tab')
key((2,0), '@shift', 0xE1, cap=CHAR, col='#fff', note='shift')
key((3,0), 'Ctrl', 0xE0, cap=CHAR, col='#fff')
key((8,6), '@uparrow', 0xE5, cap=MAROON, col='#fff', note='shift')
DOT = {'W': MAROON, 'A': TAN, 'S': RED, 'D': FN}
LC = {'R': RED, 'L': TAN, 'M': FN}
for r, s in ((1, 'QWERT'), (2, 'ASDFG'), (3, 'ZXCVB')):
    for i, ch in enumerate(s): key((r,i+1), ch, ord(ch)-61, dot=DOT.get(ch), col=LC.get(ch, INK))
for r, s in ((6, 'YUIOP'), (7, 'HJKL'), (8, 'NM')):
    for i, ch in enumerate(s): key((r,i+1), ch, ord(ch)-61, col=LC.get(ch, INK))
key((6,6), '[', 0x2F, '{', RED, '#fff')
key((7,5), ';', 0x33, ':', RED, '#fff'); key((7,6), "'", 0x34, '"', RED, '#fff')
key((8,3), ',', 0x36, '<'); key((8,4), '.', 0x37, '>', RED, '#fff'); key((8,5), '/', 0x38, '?', RED, '#fff')
key((1,6), '@up', 0x52, cap=YEL, note='up'); key((2,6), '@down', 0x51, cap=YEL, note='down')
key((6,0), '@up', 0x50, cap=YEL, note='left'); key((7,0), '@down', 0x4F, cap=YEL, note='right')
key((4,3), 'Alt', 0xE2, cap=TAN); key((4,4), 'Fn', 0x5221, cap=CHAR, col='#fff')
key((4,5), 'Space', 0x2C, cap=WHITE, note='電力充足', col=PG)
key((9,1), 'Enter', 0x28, cap=WHITE, note='使徒襲来', col=PG)
key((9,2), 'PgUp', 0x5222, cap=CHAR, col='#fff'); key((9,3), 'Super', 0xE3, cap=RED, col='#fff')
for p, k in B.items(): assert KM[(0, *p)] == k[5], (p, k[0], hex(KM[(0, *p)]))
assert set(B) == set(G)

NAMES = {0x35:'`', 0x4C:'Del', 0x39:'Caps|Lock', 0xE0:'Ctrl', 0xE3:'Super', 0xE2:'Alt', 0x31:'\\', 0x231:'|', 0x4B:'Page|up', 0x4E:'Page|down',
         0x4A:'Home', 0x4D:'End', 0x50:'@left', 0x51:'@downarrow', 0x52:'@uparrow', 0x4F:'@right', 0x2D:'-', 0x2E:'=', 0x30:']',
         0x22D:'_', 0x22E:'+', 0x22F:'{', 0x230:'}', 0x233:':', 0x234:'"', 0x46:'Print|screen', 0x53:'Num|Lock', 0x57:'+', 0x56:'−', 0x55:'*', 0x54:'/',
         0x58:'Enter', 0x62:'0', 0x63:'.'}
NAMES |= {0x39+i: f'F{i}' for i in range(1, 13)} | {0x58+i: str(i) for i in range(1, 10)}
NAMES |= {0x21E+i: s for i, s in enumerate('!@#$%^&*()')}

e = html.escape
def text(x, y, s, size, fill=INK, font='a', weight=600, anchor='middle', extra=''):
    return f'<text x="{x:.2f}" y="{y:.2f}" class="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{e(s)}</text>'

def icon(name, x, y, s, col):
    """Icons are centred on x,y and fit a box of side s."""
    h, w = s/2, max(s*.11, 1.1)
    st = f'fill="none" stroke="{col}" stroke-width="{w:.2f}" stroke-linecap="round" stroke-linejoin="round"'
    if name in ('up', 'down'):
        f = 1 if name == 'up' else -1
        return f'<path d="M{x-h*.8:.2f} {y+f*h*.8:.2f}L{x:.2f} {y-f*h*.9:.2f}L{x+h*.8:.2f} {y+f*h*.8:.2f}L{x:.2f} {y+f*h*.25:.2f}Z" fill="{col}"/>'
    if name == 'shift':
        p = [(0,-.95),(.85,0),(.4,0),(.4,.85),(-.4,.85),(-.4,0),(-.85,0)]
        return '<path d="M' + 'L'.join(f'{x+a*h:.2f} {y+b*h:.2f}' for a, b in p) + f'Z" {st}/>'
    rot = {'right': 0, 'downarrow': 90, 'left': 180, 'uparrow': 270}[name]
    return f'<g transform="rotate({rot} {x:.2f} {y:.2f})"><path d="M{x-h:.2f} {y:.2f}H{x+h:.2f}M{x+h*.4:.2f} {y-h*.55:.2f}L{x+h:.2f} {y:.2f}L{x+h*.4:.2f} {y+h*.55:.2f}" {st}/></g>'

def shade(c, f):
    v = [int(c[i:i+2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{max(0, min(255, round(a*f))):02x}' for a in v)

def base_board(u):
    o = []
    for p, (gx, gy, a, h) in G.items():
        leg, sh, cap, col, note, _, dot = B[p]
        x, y = gx*u, gy*u
        kw, kh = u*.94, u*(h-.06)
        o.append(f'<g transform="rotate({a} {x:.2f} {y:.2f})">')
        ring = {(4,4): FN, (9,2): PG}.get(p)
        if ring: o.append(f'<rect x="{x-kw/2-3.5:.2f}" y="{y-kh/2-3.5:.2f}" width="{kw+7:.2f}" height="{kh+7:.2f}" rx="{u*.17:.2f}" fill="{ring}"/>')
        o.append(f'<rect x="{x-kw/2:.2f}" y="{y-kh/2:.2f}" width="{kw:.2f}" height="{kh:.2f}" rx="{u*.12:.2f}" fill="{shade(cap,.86)}" stroke="{shade(cap,.72)}" stroke-width=".7"/>')
        tx, ty, tw, th = x-kw/2+u*.09, y-kh/2+u*.05, kw-u*.18, kh-u*.2
        o.append(f'<rect x="{tx:.2f}" y="{ty:.2f}" width="{tw:.2f}" height="{th:.2f}" rx="{u*.11:.2f}" fill="{cap}"/>')
        cy = ty + th/2
        if h > 1:
            o.append(text(x, cy-u*.06, leg, u*.23, col, weight=650))
            o.append(text(x, cy+u*.23, note, u*.15, col, 'j', 700))
        elif leg[0] == '@' and len(leg) > 1:
            o.append(icon(leg[1:], x, cy-u*.12, u*.34, col))
            o.append(text(x, ty+th-u*.09, note, u*.18, col, weight=600))
        elif note:
            o.append(text(x, cy-u*.02, leg, u*.2, col, weight=650))
            o.append(text(x, ty+th-u*.1, note, u*.145, col, weight=500))
        elif len(leg) > 1:
            o.append(text(x, cy+u*.08, leg, u*(.25 if ring else .22), col, weight=650))
        elif sh:
            o.append(text(tx+u*.17, ty+u*.29, sh, u*.23, col, weight=650))
            o.append(text(tx+u*.17, ty+th-u*.12, leg, u*.25, col, weight=650))
        else:
            o.append(text(tx+u*.1, ty+u*.35, leg, u*.33, col, weight=650, anchor='start'))
            if dot: o.append(f'<circle cx="{tx+tw-u*.15:.2f}" cy="{ty+th-u*.15:.2f}" r="{u*.065:.2f}" fill="{dot}"/>')
        o.append('</g>')
    for s, (kx, ky) in KNOBS.items():
        x, y = kx*u, ky*u
        o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{u*.46:.2f}" fill="#c9ccd0" stroke="#8d9298" stroke-width=".8"/><circle cx="{x:.2f}" cy="{y:.2f}" r="{u*.37:.2f}" fill="#e9ebed"/>')
        o.append(text(x, y-u*.02, 'Volume' if s == 'R' else 'Cursor', u*.17, INK, weight=600))
        o.append(text(x, y+u*.17, 'knob', u*.155, INK, weight=500))
    return ''.join(o)

def layer_board(n, u, strong, tint, held):
    o = []
    for p, (gx, gy, a, h) in G.items():
        x, y, code = gx*u, gy*u, KM[(n, *p)]
        kw, kh = u*.92, u*(h-.08)
        leg, sh = B[p][0], B[p][1]
        o.append(f'<g transform="rotate({a} {x:.2f} {y:.2f})">')
        rect = lambda f, s, sw=.9: f'<rect x="{x-kw/2:.2f}" y="{y-kh/2:.2f}" width="{kw:.2f}" height="{kh:.2f}" rx="{u*.13:.2f}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'
        if p == held:
            o += [rect(strong, strong), text(x, y-u*.02, leg, u*.31, '#fff', weight=700), text(x, y+u*.29, 'hold', u*.24, '#fff', weight=600)]
        elif code in (1, 0x5223):
            o.append(rect(PAPER, GHOST, .7))
            if leg[0] == '@' and len(leg) > 1: o.append(icon(leg[1:], x, y, u*.32, GHOST_T))
            else: o.append(text(x, y+u*.09, leg, u*(.27 if len(leg) < 5 else .24), GHOST_T, weight=500))
        else:
            o.append(rect(tint, strong))
            name = NAMES[code]
            if name[0] == '@' and len(name) > 1: o.append(icon(name[1:], x, y, u*.48, strong))
            elif '|' in name and len(name) > 1:
                for i, t in enumerate(name.split('|')): o.append(text(x, y-u*.05+i*u*.27, t, u*.255, strong, weight=700))
            else: o.append(text(x, y+u*.15, name, u*{1: .46, 2: .4, 3: .37}.get(len(name), .29), strong, weight=700))
        o.append('</g>')
    for kx, ky in KNOBS.values():
        o.append(f'<circle cx="{kx*u:.2f}" cy="{ky*u:.2f}" r="{u*.44:.2f}" fill="{PAPER}" stroke="{GHOST}" stroke-width=".7"/>')
    return ''.join(o)

LIGHT = {0x7820:'On / off', 0x7821:'Next|effect', 0x7822:'Previous|effect', 0x7823:'Color|+', 0x7824:'Color|−', 0x7825:'Vivid|+', 0x7826:'Vivid|−',
         0x7827:'Bright|+', 0x7828:'Bright|−', 0x7829:'Speed|+', 0x782A:'Speed|−'}
def lights(u, kw):
    o = []
    for r in (1, 2, 3):
        for c in range(1, 6):
            code = KM[(3, r, c)]
            if code == 1: continue
            x, y = (c-1)*kw + (r-1)*7, (r-1)*u
            o.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{kw-3:.2f}" height="{u-3:.2f}" rx="4" fill="{PAPER}" stroke="{INK}" stroke-width=".8"/>')
            o.append(text(x+5, y+u*.6, B[(r, c)][0], 12, INK, weight=700, anchor='start'))
            lines = LIGHT[code].split('|')
            s = ' '.join(lines) if len(lines[-1]) == 1 else None
            if s or len(lines) == 1: o.append(text(x+19, y+u*.58, s or lines[0], 9.2, INK, weight=500, anchor='start'))
            else:
                for i, t in enumerate(lines): o.append(text(x+19, y+u*.41+i*9.4, t, 8.8, INK, weight=500, anchor='start'))
    return ''.join(o)

def b64(f): return base64.b64encode(open(f'{fonts}/{f}', 'rb').read()).decode()
U, V = 58, 32.2
def svg(body, u, top=.62, extra=''):
    w, h = (W+1.12)*u, 6.06*u
    return f'<svg width="{w:.1f}" height="{h:.1f}" viewBox="{-.56*u:.2f} {-top*u+4:.2f} {w:.2f} {h:.2f}" role="img" {extra}>{body}</svg>'

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Borne keyboard guide</title>
<style>
@font-face {{ font-family: Routed; src: url(data:font/ttf;base64,{b64('routed-gothic-wide.ttf')}); }}
@font-face {{ font-family: Archivo; font-weight: 100 900; font-stretch: 62% 125%; src: url(data:font/ttf;base64,{b64('archivo.ttf')}); }}
@page {{ size: 11in 8.5in; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ width: 1056px; height: 816px; padding: 34px 38px 30px; background: {PAPER}; color: {INK}; font: 500 12px/1.4 Archivo; position: relative; overflow: hidden; }}
.a {{ font-family: Archivo; }} .j {{ font-family: "Noto Sans CJK JP", "Noto Sans Mono CJK JP", sans-serif; }}
h1, h2 {{ font-family: Routed; font-weight: 400; }}
h1 {{ font-size: 29px; line-height: 1; }}
h2 {{ font-size: 15.5px; line-height: 1.1; }}
header {{ display: flex; justify-content: space-between; align-items: end; height: 32px; }}
header p {{ font-size: 13px; }}
.board {{ position: relative; display: flex; justify-content: center; margin-top: 10px; }}
.call {{ position: absolute; bottom: 6px; width: 196px; font-size: 12px; line-height: 1.36; }}
.call h2, .map h2 {{ margin-bottom: 4px; }}
.fn {{ color: {FN}; }} .pg {{ color: {PG}; }}
.maps {{ display: flex; justify-content: space-between; margin-top: 16px; }}
.map {{ position: relative; line-height: 0; }}
.map div {{ position: absolute; bottom: 3px; width: 122px; line-height: 1.32; font-size: 11px; }}
.foot {{ display: grid; grid-template-columns: 296px 344px 1fr; gap: 26px; margin-top: 14px; padding-top: 12px; border-top: 1px solid {INK}; }}
.foot h2 {{ margin-bottom: 6px; }}
table {{ border-collapse: collapse; width: 100%; font-size: 11px; line-height: 1.25; }}
th, td {{ text-align: left; padding: 2.6px 8px 2.6px 0; font-weight: 500; vertical-align: top; }}
thead th {{ font-weight: 700; }} tbody th {{ font-weight: 700; white-space: nowrap; }}
dl {{ display: grid; grid-template-columns: auto 1fr; gap: 2.2px 10px; font-size: 11px; line-height: 1.25; }}
dt {{ font-weight: 700; white-space: nowrap; }} dd {{ margin: 0; }}
</style></head><body>
<header><h1>Your keyboard, key by key</h1><p>Small words show what a key does when its symbol isn’t clear.</p></header>
<div class="board">{svg(base_board(U), U)}
  <div class="call" style="left:0"><h2 class="fn">Hold Fn</h2>for symbols, F1 to F10 and arrow keys. Keep it down with your left thumb and press another key.</div>
  <div class="call" style="right:0"><h2 class="pg">Hold PgUp</h2>for a number pad, F11 and F12. It doesn’t page up: use Fn with the left yellow keys for that.</div>
</div>
<div class="maps">
  <div class="map">{svg(layer_board(1, V, FN, FN_T, (4,4)), V)}<div style="left:0"><h2 class="fn">With Fn</h2>Gray keys work as usual.</div></div>
  <div class="map">{svg(layer_board(2, V, PG, PG_T, (9,2)), V)}<div style="right:0;text-align:right"><h2 class="pg">With PgUp</h2>Gray keys work as usual.</div></div>
</div>
<div class="foot">
  <section><h2>Knobs</h2><table>
    <thead><tr><th></th><th>Left knob</th><th>Right knob</th></tr></thead>
    <tbody><tr><th>Turn</th><td>Cursor left, right</td><td>Volume</td></tr>
    <tr><th>Press</th><td>Mute</td><td>Next light effect</td></tr>
    <tr><th class="fn">Fn + turn</th><td>Page up, down</td><td>Light color</td></tr>
    <tr><th class="pg">PgUp + turn</th><td>Cursor up, down</td><td>Light brightness</td></tr></tbody></table></section>
  <section><h2>Lights: hold <span class="fn">Fn</span> and <span class="pg">PgUp</span> together</h2>
    <svg width="344" height="86" viewBox="-1 -1 344 86" role="img">{lights(28, 65.6)}</svg></section>
  <section><h2>Good to know</h2><dl>
    <dt>Caps Lock</dt><dd><b class="fn">Fn</b> + left Shift</dd>
    <dt>Delete forward</dt><dd><b class="fn">Fn</b> + Delete</dd>
    <dt>Print Screen</dt><dd><b class="pg">PgUp</b> + 3</dd>
    <dt>Super</dt><dd>is the Windows or Command key</dd>
    <dt>Num Lock</dt><dd><b class="pg">PgUp</b> + 6 (for the number pad)</dd>
    <dt>Change any key</dt><dd>at vial.rocks, in Chrome</dd></dl></section>
</div>
</body></html>'''
open(out, 'w').write(page)
