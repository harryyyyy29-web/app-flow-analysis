import sys, struct, bisect
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xref_tool as X
path = sys.argv[1]; lits = sys.argv[2:]
d, loads, secs = X.load(path); starts = X.fde_starts(d, secs)
t = secs['.text']; toff, tsize, taddr = t[4], t[5], t[3]
n = tsize // 4
words = struct.unpack_from('<%dI' % n, d, toff)
def cstr(va):
    o = X.va2off(loads, va)
    if o is None or o == 0 or d[o-1] != 0: return None
    e = d.index(b'\0', o)
    s = d[o:e]
    if 4 <= len(s) < 300:
        try: return s.decode('utf-8')
        except: return None
def fn_strings(fs):
    k = bisect.bisect_right(starts, fs); fe = starts[k] if k < len(starts) else fs + 0x4000
    out = []
    for pc in range(fs, fe, 4):
        i = (pc - taddr) // 4
        w = words[i]
        if (w & 0x9f000000) == 0x90000000:
            rd = w & 0x1f; immlo = (w >> 29) & 3; immhi = (w >> 5) & 0x7ffff
            imm = (immhi << 2) | immlo
            if imm & (1 << 20): imm -= 1 << 21
            page = (pc & ~0xfff) + (imm << 12)
            for j in range(1, 6):
                if i + j >= n: break
                w2 = words[i + j]
                if (w2 & 0xff800000) == 0x91000000 and ((w2 >> 5) & 0x1f) == rd:
                    va = page + ((w2 >> 10) & 0xfff)
                    s = cstr(va)
                    if s: out.append((pc, s))
                    break
    return fs, fe, out
for lit in lits:
    b = lit.encode(); pos = 0; seen = set()
    while True:
        i = d.find(b, pos)
        if i < 0: break
        pos = i + 1
        if i == 0 or d[i-1] != 0: continue
        va = X.off2va(loads, i)
        for pc in X.scan_adrp_add(d, secs, loads, va):
            fs = X.containing(starts, pc)
            if fs in seen: continue
            seen.add(fs)
            fs, fe, out = fn_strings(fs)
            print('=== "%s" xref 0x%x in func 0x%x-0x%x (%d bytes)' % (lit[:60], pc, fs, fe, fe - fs))
            for p, s in out:
                mark = '  <<<<' if lit in s else ''
                print('  0x%x  %s%s' % (p, s.replace('\n', ' ')[:170], mark))
