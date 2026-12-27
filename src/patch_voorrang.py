# patch_voorrang.py SRCDIR: the threads of Firefox that show pictures and sound go before the page's own JavaScript when both want the processor (needs RLIMIT_NICE, see overlay/etc/security/limits.d/90-poweros.conf; without it nothing changes)
import sys
R = sys.argv[1] + '/'
def ed(f, *pairs):
    s = open(R + f).read()
    for a, b in pairs:
        if b in s: print('already', f); continue
        assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(R + f, 'w').write(s)
ed('xpcom/threads/nsThreadUtils.cpp', ('''void NS_SetCurrentThreadName(const char* aName) {
  PR_SetCurrentThreadName(aName);
''', '''#if defined(XP_LINUX) && !defined(ANDROID)
// PowerOS: with only two processors a busy page keeps the threads that draw and
// that play video waiting, and pictures get lost. Let those go first. Threads
// that they start get the same priority. This fails without harm when the user
// has no right to it.
static void SetNiceForThreadName(const char* aName) {
  static constexpr const char* kFirst[] = {
      "Renderer",   "Compositor",   "SoftwareVsync", "ImageBridge", "VideoBridge",
      "MediaSuper", "MediaDecoder", "MediaPDecoder", "RemVid",      "IPC I/O"};
  for (const char* name : kFirst) {
    if (!strncmp(aName, name, strlen(name))) {
      setpriority(PRIO_PROCESS, 0, -3);
      return;
    }
  }
}
#endif

void NS_SetCurrentThreadName(const char* aName) {
  PR_SetCurrentThreadName(aName);
#if defined(XP_LINUX) && !defined(ANDROID)
  SetNiceForThreadName(aName);
#endif
'''), ('#include "nsThreadUtils.h"\n', '''#include "nsThreadUtils.h"

#if defined(XP_LINUX) && !defined(ANDROID)
#  include <string.h>
#  include <sys/resource.h>
#endif
'''))
ed('ipc/glue/GeckoChildProcessHost.cpp', ('#  include "mozilla/SandboxLaunch.h"\n', '#  include "mozilla/SandboxLaunch.h"\n#  include <sys/resource.h>\n'), ('''    return ProcessLaunchPromise::CreateAndReject(result.unwrapErr(), __func__);
  }
  return ProcessLaunchPromise::CreateAndResolve(std::move(mResults), __func__);
}
#endif  // XP_UNIX
''', '''    return ProcessLaunchPromise::CreateAndReject(result.unwrapErr(), __func__);
  }
#  if defined(XP_LINUX) && defined(MOZ_SANDBOX) && !defined(ANDROID)
  // PowerOS: see SetNiceForThreadName; the sandbox of the video decoder does
  // not let it do this itself.
  if (mProcessType == GeckoProcessType_RDD) {
    setpriority(PRIO_PROCESS, mResults.mHandle, -3);
  }
#  endif
  return ProcessLaunchPromise::CreateAndResolve(std::move(mResults), __func__);
}
#endif  // XP_UNIX
'''))
print('ok')
