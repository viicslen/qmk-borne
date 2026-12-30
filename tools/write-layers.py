#!/usr/bin/env python3
"""Write layers 1-3 to the Borne over USB (VIA/Vial protocol). --restore FILE puts back a read-keymap.py dump."""
import glob, os, re, select, sys

K = {'_':1,'GRV':0x35,'DEL':0x4C,'CAPS':0x39,'LCTL':0xE0,'LGUI':0xE3,'LALT':0xE2,'BSLS':0x31,'PIPE':0x231,
     'PGUP':0x4B,'PGDN':0x4E,'HOME':0x4A,'END':0x4D,'LEFT':0x50,'DOWN':0x51,'UP':0x52,'RGHT':0x4F,'MINS':0x2D,'EQL':0x2E,
     'LBRC':0x2F,'RBRC':0x30,'UNDS':0x22D,'PLUS':0x22E,'LCBR':0x22F,'RCBR':0x230,'COLN':0x233,'DQUO':0x234,'MUTE':0xA8,
     'PSCR':0x46,'NUM':0x53,'PPLS':0x57,'PMNS':0x56,'PAST':0x55,'PSLS':0x54,'PENT':0x58,'P0':0x62,'PDOT':0x63,
     'MO3':0x5223,'TOG':0x7820,'NEXT':0x7821,'PREV':0x7822,'HUI':0x7823,'HUD':0x7824,'SAI':0x7825,'SAD':0x7826,
     'VAI':0x7827,'VAD':0x7828,'SPI':0x7829,'SPD':0x782A}
K |= {f'F{i}':0x39+i for i in range(1,13)} | {f'P{i}':0x58+i for i in range(1,10)}
K |= {n:0x21E+i for i,n in enumerate(('EXLM','AT','HASH','DLR','PERC','CIRC','AMPR','ASTR','LPRN','RPRN'))}

LAYERS = {
1: '''GRV F1 F2 F3 F4 F5                      F6 F7 F8 F9 F10 DEL
      _ EXLM AT HASH DLR PERC PGUP      HOME CIRC AMPR ASTR LPRN RPRN RBRC
      CAPS LCTL LGUI LALT PIPE BSLS PGDN END LEFT DOWN UP RGHT MINS EQL
      _ _ _ _ _ _ MUTE                  TOG UNDS PLUS LCBR RCBR COLN DQUO
      _ _ _                             _ MO3 _''',
2: '''_ F11 F12 PSCR _ _                      NUM _ _ _ _ _
      _ _ _ _ _ _ _                     _ PPLS P7 P8 P9 PAST _
      _ _ _ _ _ _ _                     _ PMNS P4 P5 P6 PSLS _
      _ _ _ _ _ _ MUTE                  _ P0 P1 P2 P3 PENT PDOT
      _ MO3 _                           _ _ _''',
3: '''_ _ _ _ _ _                             _ _ _ _ _ _
      _ TOG NEXT HUI SAI VAI _          _ _ _ _ _ _ _
      _ PREV HUD SAD VAD SPI _          _ _ _ _ _ _ _
      _ SPD _ _ _ _ MUTE                NEXT _ _ _ _ _ _
      _ _ _                             _ _ _'''}
ENC = {1:(('PGDN','PGUP'),('HUD','HUI')), 2:(('DOWN','UP'),('VAD','VAI')), 3:(('PREV','NEXT'),('SPD','SPI'))}

POS  = [(0,c) for c in range(6)] + [(5,c) for c in range(1,7)]
for r in (1,2,3): POS += [(r,c) for c in range(7)] + [(r+5,c) for c in range(7)]
POS += [(4,c) for c in (3,4,5)] + [(9,c) for c in (1,2,3)]

def target():
    keys, enc = {}, {}
    for l,s in LAYERS.items():
        t = s.split(); assert len(t) == 60, (l,len(t))
        keys |= {(l,*p):K[k] for p,k in zip(POS,t)}
        enc |= {(l,e,d):K[k] for e,pair in enumerate(ENC[l]) for d,k in enumerate(pair)}
    return keys, enc

def from_dump(path):
    s = open(path).read(); keys, enc = {}, {}
    for l,body in re.findall(r'^layer (\d+)\n((?:  .*\n)+)', s, re.M):
        for r,row in enumerate(body.strip('\n').split('\n')):
            for c,v in enumerate(row.split()): keys[int(l),r,c] = int(v,16)
    for l,e,v in re.findall(r'^enc (\d) (\d) (\w{8})', s, re.M):
        enc[int(l),int(e),0], enc[int(l),int(e),1] = int(v[:4],16), int(v[4:],16)
    assert len(keys) == 420 and len(enc) == 24
    return keys, enc

keys, enc = from_dump(sys.argv[2]) if sys.argv[1:2] == ['--restore'] else target()
fd = None
for h in glob.glob('/sys/class/hidraw/hidraw*'):
    if ':00006401:000045D4' in open(h+'/device/uevent').read().upper() and open(h+'/device/report_descriptor','rb').read().startswith(b'\x06\x60\xff'):
        fd = os.open('/dev/'+os.path.basename(h), os.O_RDWR|os.O_NONBLOCK)
assert fd is not None, 'keyboard not found'
def q(*b):
    os.write(fd, b'\0'+bytes(b).ljust(32,b'\0'))
    assert select.select([fd],[],[],2)[0], 'no reply'
    return os.read(fd,32)
getk = lambda l,r,c: int.from_bytes(q(4,l,r,c)[4:6],'big')
gete = lambda l,e,d: int.from_bytes(q(0xFE,3,l,e)[2*d:2*d+2],'big')
n = 0
for (l,r,c),v in keys.items():
    if getk(l,r,c) != v: q(5,l,r,c,v>>8,v&255); n += 1
for (l,e,d),v in enc.items():
    if gete(l,e,d) != v: q(0xFE,4,l,e,d,v>>8,v&255); n += 1
bad = [k for k,v in keys.items() if getk(*k) != v] + [k for k,v in enc.items() if gete(*k) != v]
print(f'{n} changes written, {len(bad)} mismatches', bad)
sys.exit(bool(bad))
