#!/usr/bin/env python3
"""Print the Borne's live keymap and knobs over USB, without changing anything. write-layers.py --restore reads this format."""
import glob,os,select,struct,sys
found=False
for h in sorted(glob.glob('/sys/class/hidraw/hidraw*')):
    u=open(h+'/device/uevent').read()
    if ':00006401:000045D4' not in u.upper(): continue
    rd=open(h+'/device/report_descriptor','rb').read()
    dev='/dev/'+os.path.basename(h)
    if not rd.startswith(b'\x06\x60\xff'): continue
    found=True
    fd=os.open(dev,os.O_RDWR|os.O_NONBLOCK)
    def q(*b):
        os.write(fd,b'\0'+bytes(b).ljust(32,b'\0'))
        r,_,_=select.select([fd],[],[],1); return os.read(fd,32) if r else None
    print('via proto',q(0x01)[:3].hex()); n=q(0x11)[1]; print('layers',n)
    print('macros',q(0x0C)[1],'macro buf',struct.unpack('>H',q(0x0D)[1:3])[0])
    print('vial id',q(0xFE,0x00)[:16].hex())
    size=n*10*7*2; buf=b''
    while len(buf)<size:
        k=min(28,size-len(buf)); r=q(0x12,len(buf)>>8,len(buf)&255,k); buf+=r[4:4+k]
    kc=struct.unpack('>%dH'%(size//2),buf)
    for l in range(n):
        print('layer',l)
        for r in range(10): print('  ',' '.join('%04x'%x for x in kc[l*70+r*7:l*70+r*7+7]))
    for l in range(n):
        for e in range(2): print('enc',l,e,q(0xFE,0x03,l,e)[:4].hex())
if not found: sys.exit('keyboard not found')
