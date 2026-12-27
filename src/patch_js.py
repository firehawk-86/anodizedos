# patch_js.py SRCDIR: SpiderMonkey's portable baseline interpreter on big-endian machines
import sys
d = sys.argv[1] + '/'
def sub(f, a, b, n=1):
    s = open(d + f).read(); assert s.count(a) == n, (f, a[:60], s.count(a)); open(d + f, 'w').write(s.replace(a, b)); print('patched', f)
# a 32-bit stub field is written as a whole word (copyStubData), so it must be read as a word too; reading 4 bytes gives the empty upper half on big-endian
sub('js/src/jit/CacheIRCompiler.h', '''    MOZ_ASSERT(uintptr_t(stubData + offset) % sizeof(int32_t) == 0);
    return *reinterpret_cast<const int32_t*>(stubData + offset);
''', '''    MOZ_ASSERT(uintptr_t(stubData + offset) % sizeof(int32_t) == 0);
    return int32_t(*reinterpret_cast<const uintptr_t*>(stubData + offset));
''')
