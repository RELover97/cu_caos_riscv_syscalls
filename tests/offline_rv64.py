#!/usr/bin/env python3
"""Limited RV64I interpreter for offline checking of *uncompressed* raw ELF examples.
Not QEMU or a Linux kernel. Models only read/write/brk/exit_group, with fault injection.
Build with RV64G (no C) and --no-relax; use real make test on Debian.
"""
from pathlib import Path
import struct
import sys
from collections import deque
from test import cases
MASK=(1<<64)-1

def sx(x,n): return x-(1<<n) if x&(1<<(n-1)) else x

def run(path, data=b'', reads=(), writes=(), brk_fail=False):
    elf=Path(path).read_bytes()
    assert elf[:6]==b'\x7fELF\x02\x01'
    pc,phoff=struct.unpack_from('<QQ',elf,24)
    entsize,num=struct.unpack_from('<HH',elf,54)
    mem={}; end=0
    for i in range(num):
        typ,flags,off,va,pa,fs,ms,align=struct.unpack_from('<IIQQQQQQ',elf,phoff+i*entsize)
        if typ==1:
            mem.update((va+j,elf[off+j] if j<fs else 0) for j in range(ms));end=max(end,va+ms)
    brk=(end+4095)&~4095; r=[0]*32; r[2]=0x80000000
    out=bytearray(); data=deque(data); reads=deque(reads);writes=deque(writes)
    def load(p,n):return int.from_bytes(bytes(mem[p+i] for i in range(n)),'little')
    def store(p,n,v):
        for i in range(n):
            assert p+i in mem,hex(p+i);mem[p+i]=(v>>(8*i))&255
    for _ in range(2_000_000):
        ins=load(pc,4); op=ins&127; rd=(ins>>7)&31; f=(ins>>12)&7; a=(ins>>15)&31; b=(ins>>20)&31; f7=ins>>25
        old=pc;pc+=4;v=None; A,B=r[a],r[b]
        if op==0x17:v=old+sx(ins&0xfffff000,32)
        elif op==0x37:v=sx(ins&0xfffff000,32)
        elif op==0x13:
            imm=sx(ins>>20,12)
            if f==0:v=A+imm
            elif f==4:v=A^imm
            elif f==3:v=int(A<(imm&MASK))
            else:raise ValueError(hex(ins))
        elif op==0x33:
            if f==0:v=A-B if f7==32 else A+B
            elif f==3:v=int(A<B)
            elif f==4:v=A^B
            else:raise ValueError(hex(ins))
        elif op==0x03:
            assert f==4;v=load(A+sx(ins>>20,12),1)
        elif op==0x23:
            assert f==0;store(A+sx(((ins>>25)<<5)|rd,12),1,B)
        elif op==0x63:
            imm=sx(((ins>>31)<<12)|(((ins>>7)&1)<<11)|(((ins>>25)&63)<<5)|(((ins>>8)&15)<<1),13)
            take={0:A==B,1:A!=B,4:sx(A,64)<sx(B,64),5:sx(A,64)>=sx(B,64),6:A<B,7:A>=B}[f]
            if take:pc=old+imm
        elif op==0x6f:
            imm=sx(((ins>>31)<<20)|(((ins>>12)&255)<<12)|(((ins>>20)&1)<<11)|(((ins>>21)&1023)<<1),21)
            v=pc;pc=old+imm
        elif ins==0x73:
            num,fd,buf,cnt=r[17],r[10],r[11],r[12]
            if num in (93,94):return (fd&255,bytes(out))
            if num==63:
                n=reads.popleft() if reads else min(cnt,len(data))
                if n>0:
                    assert n<=cnt and n<=len(data)
                    for i in range(n):store(buf+i,1,data.popleft())
                r[10]=n&MASK
            elif num==64:
                n=writes.popleft() if writes else (cnt if fd==1 else -9)
                if n>0:
                    assert n<=cnt
                    out.extend(load(buf+i,1) for i in range(n))
                r[10]=n&MASK
            elif num==214:
                if fd!=0 and not brk_fail:
                    if fd>brk:mem.update((p,0) for p in range(brk,fd))
                    elif fd<brk:
                        for p in range(fd,brk):mem.pop(p,None)
                    brk=fd
                r[10]=brk
            else:raise ValueError(f'Unsupported syscall {num}')
        else:raise ValueError(hex(ins))
        if v is not None and rd:r[rd]=v&MASK
        r[0]=0
    raise RuntimeError('instruction limit')

if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'build/offline';count=0
    def check(name,expected,data=b'',**kw):
        global count
        result=run(root/name,data,**kw);assert result==expected,(name,result,expected);count+=1
    hello=b'Hello, world!\n'
    check('06_raw_start',(0,hello))
    check('07_read_once',(0,b'abc'),b'abc')
    check('07_read_once',(0,b''))
    check('07_read_once',(0,b'12345678'),b'123456789')
    check('08_bad_fd',(0,b''))
    check('09_brk',(0,b'H\n'))
    check('09_brk',(1,b''),brk_fail=True)
    check('task0_hello',(0,hello))
    check('task0_hello',(0,hello),writes=(-4,5,3,6))
    check('task0_hello',(1,b'Hello'),writes=(5,-5))
    check('task0_hello',(1,b''),writes=(0,))
    for data in cases():check('task1_upper',(0,data.upper()),data)
    check('task1_upper',(0,b'AZ!'),b'az!',reads=(-4,1,-4,1,1,0),writes=(-4,1,-4,1,1))
    check('task1_upper',(1,b'A'),b'az',reads=(1,-5))
    check('task1_upper',(1,b''),b'a',writes=(0,))
    check('task1_upper',(1,b''),b'a',writes=(-5,))
    print(f'{count} offline RV64I ELF tests passed (model syscalls, not QEMU)')
