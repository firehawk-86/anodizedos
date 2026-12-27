# patch_firefox.py SRCDIR: colour bugs of Firefox 146 on big-endian machines
import sys
d = sys.argv[1] + '/'
def sub(f, a, b, n=1):
    s = open(d + f).read(); assert s.count(a) == n, (f, a[:50], s.count(a)); open(d + f, 'w').write(s.replace(a, b)); print('patched', f)
# video (VP9, AV1, H.264): the red-difference part of green went to the wrong half of the 32-bit word
sub('gfx/wr/swgl/src/composite.h', '''    gg = addsat(gg, bit_cast<V8<int16_t>>(bit_cast<V4<uint32_t>>(gg) >> 16));
''', '''#if defined(__BYTE_ORDER__) && __BYTE_ORDER__ == __ORDER_BIG_ENDIAN__
    gg = addsat(gg, bit_cast<V8<int16_t>>(bit_cast<V4<uint32_t>>(gg) << 16));
#else
    gg = addsat(gg, bit_cast<V8<int16_t>>(bit_cast<V4<uint32_t>>(gg) >> 16));
#endif
''')
# AVIF pictures: the conversion gives BGRA bytes, the image frame takes them for native ARGB (blue ended up as transparency)
f = 'image/decoders/nsAVIFDecoder.cpp'
sub(f, '''  MOZ_LOG(sAVIFLog, LogLevel::Debug,
          ("[this=%p] calling SurfacePipeFactory::CreateSurfacePipe", this));
''', '''#if MOZ_BIG_ENDIAN()
  // ConvertYCbCrToRGB32 leaves BGRA bytes, the image frame expects native ARGB.
  if (!gfx::SwizzleData(rgbBuf.get(), rgbStride.value(), SurfaceFormat::B8G8R8X8,
                        rgbBuf.get(), rgbStride.value(), SurfaceFormat::X8R8G8B8,
                        rgbSize)) {
    return AsVariant(NonDecoderResult::ConvertYCbCrFailure);
  }
  format = decodedData->mAlpha ? SurfaceFormat::OS_RGBA : SurfaceFormat::OS_RGBX;
  const int32_t kGreen = 2, kAlpha = 0;
#else
  const int32_t kGreen = 1, kAlpha = 3;
#endif

  MOZ_LOG(sAVIFLog, LogLevel::Debug,
          ("[this=%p] calling SurfacePipeFactory::CreateSurfacePipe", this));
''')
sub(f, '#include "mozilla/UniquePtrExtensions.h"', '#include "mozilla/gfx/Swizzle.h"\n#include "mozilla/UniquePtrExtensions.h"')
sub(f, 'rowPtr[i * bytesPerPixel + 1]', 'rowPtr[i * bytesPerPixel + kGreen]'); sub(f, 'rowPtr[i * bytesPerPixel + 3]', 'rowPtr[i * bytesPerPixel + kAlpha]')
# newer C libraries define once_flag and call_once in stdlib.h too
import hashlib, json
g = 'third_party/rust/glslopt/'; h = 'glsl-optimizer/include/c11/threads_posix.h'; s = open(d + g + h).read(); a = 'typedef pthread_once_t  once_flag;' if 'typedef pthread_once_t  once_flag;' in s else 'typedef pthread_once_t once_flag;'
i = s.index('#include', 0); j = s.index('\n', s.rindex('#include')) + 1
open(d + g + h, 'w').write(s[:j] + '#define once_flag mesa_once_flag\n#define call_once mesa_call_once\n' + s[j:])
c = json.load(open(d + g + '.cargo-checksum.json')); c['files'][h] = hashlib.sha256(open(d + g + h, 'rb').read()).hexdigest(); json.dump(c, open(d + g + '.cargo-checksum.json', 'w')); print('patched glslopt')
# the software renderer: gcc keeps every vector in a union in memory (very slow on the 970, store-to-load stalls); clang keeps them in AltiVec registers
sub('gfx/wr/swgl/build.rs', """    let mut build = cc::Build::new();
    build.cpp(true);

    let _suppressed""", """    let mut build = cc::Build::new();
    build.cpp(true);
    if let Ok(cxx) = std::env::var("SWGL_CLANG") {
        build.compiler(cxx).no_default_flags(true);
        for f in std::env::var("SWGL_CLANG_FLAGS").unwrap_or_default().split_whitespace() {
            build.flag(f);
        }
        for v in ["CXXFLAGS", "TARGET_CXXFLAGS", "CXXFLAGS_powerpc64_unknown_linux_gnu", "CXXFLAGS_powerpc64-unknown-linux-gnu"] {
            std::env::remove_var(v);
        }
        println!("cargo:rerun-if-env-changed=SWGL_CLANG_FLAGS");
    }
    println!("cargo:rerun-if-env-changed=SWGL_CLANG");

    let _suppressed""")
