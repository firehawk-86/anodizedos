# patch_mpv.py SRCDIR: mpv packs byte-wise pixel formats with 32/64-bit words and assumes a little-endian CPU; OSD, logo and zimg output had swapped colours on ppc64
import re, sys
d = sys.argv[1]
f = d + '/video/repack.c'; s = open(f).read()
a = s.index('#define PA_WORD_4('); s = s[:a] + '''// Shift of the component at bit position sh, counted from the first byte in memory.
#define SH(packed_bits, comp_bits, sh) \\
    MP_SELECT_LE_BE(sh, (packed_bits) - (comp_bits) - (sh))

''' + s[a:]
n = 0
def fix(m):
    global n
    kind, name, word, plane, rest = m.groups(); w = int(word); p = int(plane); k = int(re.search(r'WORD_(\d)', kind).group(1))
    if '10' in name: return m.group(0)      # 10-bit formats really are defined as words
    v = [x.strip() for x in rest.split(',')]
    v[:k] = ['SH(%d, %d, %s)' % (w, p, x) for x in v[:k]]; n += 1
    return '%s(%s, uint%d_t, uint%d_t, %s)' % (kind, name, w, p, ', '.join(v))
s = re.sub(r'^((?:PA|UN)_WORD_\d)\((\w+),\s*uint(\d+)_t,\s*uint(\d+)_t,\s*([^)]*)\)$', fix, s, flags=re.M)
assert n >= 12, n
if '"osdep/endian.h"' not in s: s = s.replace('#include "video/', '#include "osdep/endian.h"\n#include "video/', 1) if '#include "video/' in s else s.replace('#include "repack.h"', '#include "osdep/endian.h"\n#include "repack.h"', 1)
open(f, 'w').write(s)
# sub-bitmaps are native 32-bit words with alpha in the top byte
f = d + '/sub/draw_bmp.c'; s = open(f).read()
i = s.index('overlay_fmt = IMGFMT_BGRA;'); s = s.replace('overlay_fmt = IMGFMT_BGRA;', 'overlay_fmt = @KEEP@;', 1)
s = s.replace('IMGFMT_BGRA', 'IMGFMT_BGRA_WORD').replace('@KEEP@', 'IMGFMT_BGRA')
j = s.index('\n', s.rindex('#include "')) + 1
s = s[:j] + '\n// MSB=A, LSB=B in native words\n#define IMGFMT_BGRA_WORD MP_SELECT_LE_BE(IMGFMT_BGRA, IMGFMT_ARGB)\n' + s[j:]
if '"osdep/endian.h"' not in s: s = s.replace('#include "', '#include "osdep/endian.h"\n#include "', 1)
open(f, 'w').write(s); print('patched', n, 'packers')
# the largest output of a helper program is stored in 64 bits and was read as 32: 0 on a big-endian processor, so scripts got nothing back and YouTube did not work.
# The same kind of slip with a yes/no value whose default was given as a whole number.
f = d + '/player/command.c'; s = open(f).read()
for a, b in (('.max_size = cmd->args[2].v.i,', '.max_size = cmd->args[2].v.i64,'),
             ('{"playback_only", OPT_BOOL(v.b), OPTDEF_INT(1)}', '{"playback_only", OPT_BOOL(v.b), .defval = (void *)&(const bool){true}}')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(f, 'w').write(s); print('patched subprocess')
# the thread that shows the pictures goes before the work of unpacking them (limits.d/90-poweros.conf allows it). With 1080p on the dual 2.0 it was waiting for a
# processor nearly as long as it worked, and pictures came late. Where it is not allowed, nothing happens.
f = d + '/video/out/vo.c'; s = open(f).read()
for a, b in (('    mp_thread_set_name("vo");\n', '    mp_thread_set_name("vo");\n#ifdef __linux__\n    setpriority(PRIO_PROCESS, syscall(SYS_gettid), -10);\n#endif\n'),
             ('#include <math.h>\n', '#include <math.h>\n#ifdef __linux__\n#include <sys/resource.h>\n#include <sys/syscall.h>\n#include <unistd.h>\n#endif\n')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(f, 'w').write(s); print('patched the priority of the vo thread')
