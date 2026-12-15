#!/usr/bin/env python3
"""Minimal AArch64 ELF helper: find code that references a string (ADRP+ADD) and the containing function
(start taken from .eh_frame_hdr search table). Usage:
  xref_tool.py <elf> str "<literal>"        -> list xref sites + function starts
  xref_tool.py <elf> func <hexVA>           -> function bounds for an address
"""
import struct, sys

def load(path):
    d = open(path, 'rb').read()
    assert d[:4] == b'\x7fELF' and d[4] == 2
    e_phoff, = struct.unpack_from('<Q', d, 0x20)
    e_shoff, = struct.unpack_from('<Q', d, 0x28)
    e_phentsize, e_phnum = struct.unpack_from('<HH', d, 0x36)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from('<HHH', d, 0x3a)
    loads = []
    for i in range(e_phnum):
        o = e_phoff + i * e_phentsize
        p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from('<IIQQQQQQ', d, o)
        if p_type == 1:
            loads.append((p_offset, p_vaddr, p_filesz, p_flags))
    secs = {}
    shs = []
    for i in range(e_shnum):
        o = e_shoff + i * e_shentsize
        sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size = struct.unpack_from('<IIQQQQ', d, o)
        shs.append((sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size))
    stro = shs[e_shstrndx][4]
    for sh in shs:
        n = d[stro + sh[0]: d.index(b'\0', stro + sh[0])].decode()
        secs[n] = sh
    return d, loads, secs

def off2va(loads, off):
    for po, pv, pf, fl in loads:
        if po <= off < po + pf:
            return pv + (off - po)
    return None

def va2off(loads, va):
    for po, pv, pf, fl in loads:
        if pv <= va < pv + pf:
            return po + (va - pv)
    return None

def fde_starts(d, secs):
    h = secs['.eh_frame_hdr']
    off, addr = h[4], h[3]
    ver, ptr_enc, cnt_enc, tab_enc = d[off], d[off+1], d[off+2], d[off+3]
    assert ver == 1 and tab_enc == 0x3b, (ver, hex(tab_enc))
    p = off + 4
    # eh_frame_ptr (enc ptr_enc, pcrel|sdata4 typically 0x1b)
    p += 4
    assert cnt_enc == 0x03, hex(cnt_enc)  # udata4
    cnt, = struct.unpack_from('<I', d, p); p += 4
    starts = []
    for i in range(cnt):
        a, b = struct.unpack_from('<ii', d, p + 8 * i)
        starts.append(addr + a)  # datarel: relative to eh_frame_hdr
    starts.sort()
    return starts

def containing(starts, va):
    import bisect
    i = bisect.bisect_right(starts, va) - 1
    return starts[i] if i >= 0 else None

def scan_adrp_add(d, secs, loads, target_va):
    t = secs['.text']
    toff, tsize, taddr = t[4], t[5], t[3]
    hits = []
    mv = memoryview(d)
    n = tsize // 4
    words = struct.unpack_from('<%dI' % n, d, toff)
    page_t = target_va & ~0xfff
    for i, w in enumerate(words):
        if (w & 0x9f000000) == 0x90000000:  # ADRP
            rd = w & 0x1f
            immlo = (w >> 29) & 3
            immhi = (w >> 5) & 0x7ffff
            imm = (immhi << 2) | immlo
            if imm & (1 << 20):
                imm -= 1 << 21
            pc = taddr + 4 * i
            page = (pc & ~0xfff) + (imm << 12)
            if page != page_t:
                continue
            # look ahead a few insns for ADD rd, rd, #lo12 (or any reg using rd)
            for j in range(1, 6):
                if i + j >= n:
                    break
                w2 = words[i + j]
                if (w2 & 0xff800000) == 0x91000000:  # ADD (imm) 64-bit, shift 0
                    rn = (w2 >> 5) & 0x1f
                    imm12 = (w2 >> 10) & 0xfff
                    if rn == rd and page + imm12 == target_va:
                        hits.append(pc)
                        break
    return hits

if __name__ == '__main__':
    path, cmd = sys.argv[1], sys.argv[2]
    d, loads, secs = load(path)
    starts = fde_starts(d, secs)
    if cmd == 'str':
        lit = sys.argv[3].encode()
        res = []
        pos = 0
        while True:
            i = d.find(lit, pos)
            if i < 0:
                break
            # require start-of-string (preceded by NUL)
            if i == 0 or d[i-1] == 0:
                res.append(i)
            pos = i + 1
        for off in res:
            va = off2va(loads, off)
            print('string file_off=0x%x va=0x%x' % (off, va))
            for pc in scan_adrp_add(d, secs, loads, va):
                print('  xref at 0x%x  func_start=0x%x  (+0x%x)' % (pc, containing(starts, pc), pc - containing(starts, pc)))
    elif cmd == 'func':
        va = int(sys.argv[3], 16)
        s = containing(starts, va)
        # next start
        import bisect
        k = bisect.bisect_right(starts, va)
        e = starts[k] if k < len(starts) else None
        print('func 0x%x - 0x%x' % (s, e))
