# patch_scherm.py SRCDIR: the last step of Firefox's picture to the screen on big-endian machines, and the look of its window buttons
import sys
d = sys.argv[1] + '/'
def sub(f, a, b, n=1):
    s = open(d + f).read(); assert s.count(a) == n, (f, a[:60], s.count(a)); open(d + f, 'w').write(s.replace(a, b)); print('patched', f)
f = 'gfx/webrender_bindings/RenderCompositorSWGL.cpp'
# 1. swap only what was drawn (was: the whole window, for every blinking cursor), before a temporary surface is copied, and without the exception for pieces of 46 or 64 pixels high
s = open(d + f).read(); i = s.index('#if MOZ_BIG_ENDIAN()\n  // One swizzle to rule them all.'); j = s.index('#endif\n', i) + 7
s = s[:i] + s[j:].lstrip('\n'); open(d + f, 'w').write(s)
sub(f, '''  MOZ_ASSERT(mMappedData != nullptr);
  if (mSurface) {
''', '''  MOZ_ASSERT(mMappedData != nullptr);
#if MOZ_BIG_ENDIAN()
  if (aDirty) {
    // SWGL leaves B, G, R, A in memory; the X server wants native ARGB words.
    LayoutDeviceIntRect all = mDirtyRegion.GetBounds();
    gfx::IntSize size = mSurface ? mSurface->GetSize() : mDT->GetSize();
    gfx::IntPoint origin = size == all.Size().ToUnknownSize()
                               ? all.TopLeft().ToUnknownPoint()
                               : gfx::IntPoint(0, 0);
    for (auto iter = mDirtyRegion.RectIter(); !iter.Done(); iter.Next()) {
      gfx::IntRect r = (iter.Get().ToUnknownRect() - origin)
                           .Intersect(gfx::IntRect(gfx::IntPoint(), size));
      for (int y = r.y; y < r.YMost(); y++) {
        SwapRow(reinterpret_cast<uint32_t*>(mMappedData + y * mMappedStride) +
                    r.x,
                r.width);
      }
    }
  }
#endif
  if (mSurface) {
''')
sub(f, '''void RenderCompositorSWGL::CommitMappedBuffer(bool aDirty) {
''', '''#if MOZ_BIG_ENDIAN()
static void SwapRow(uint32_t* aPixels, int aCount) {
#  ifdef __ALTIVEC__
  while (aCount > 0 && (reinterpret_cast<uintptr_t>(aPixels) & 15)) {
    *aPixels = __builtin_bswap32(*aPixels);
    aPixels++;
    aCount--;
  }
  const __vector unsigned char order = {3,  2,  1, 0, 7,  6,  5,  4,
                                        11, 10, 9, 8, 15, 14, 13, 12};
  for (; aCount >= 4; aCount -= 4, aPixels += 4) {
    __vector unsigned char v =
        __builtin_vec_ld(0, reinterpret_cast<unsigned char*>(aPixels));
    __builtin_vec_st(__builtin_vec_perm(v, v, order), 0,
                     reinterpret_cast<unsigned char*>(aPixels));
  }
#  endif
  for (; aCount > 0; aCount--, aPixels++) {
    *aPixels = __builtin_bswap32(*aPixels);
  }
}
#endif

void RenderCompositorSWGL::CommitMappedBuffer(bool aDirty) {
''')
# 2. what GTK draws for Firefox (the window's shadow in the rounded corners, menus): cairo makes native words, the rest of Firefox wants B, G, R, A in memory
f = 'widget/gtk/nsNativeThemeGTK.cpp'
sub(f, '  if (aDrawTarget->LockBits(&data, &size, &stride, &format, &origin)) {', '''  if (MOZ_LITTLE_ENDIAN() &&
      aDrawTarget->LockBits(&data, &size, &stride, &format, &origin)) {''')
sub(f, '''      // Unmap the surface before using it as a source
''', '''#if MOZ_BIG_ENDIAN()
      if (cr) {
        cairo_surface_flush(surf);
        for (int y = 0; y < aDrawSize.height; y++) {
          uint32_t* row = reinterpret_cast<uint32_t*>(map.mData + y * map.mStride);
          for (int x = 0; x < aDrawSize.width; x++) {
            row[x] = __builtin_bswap32(row[x]);
          }
        }
      }
#endif

      // Unmap the surface before using it as a source
''')
# 3. the same round red, yellow and green buttons as every other window (sizes and colours measured from the xfwm4 theme)
f = 'browser/themes/linux/browser.css'; s = open(d + f).read(); s = s[:s.index('\n/* PowerOS: ')] if '\n/* PowerOS: ' in s else s
s += '''
/* PowerOS: the same round buttons as every other window */
.titlebar-buttonbox {
  --titlebar-button-size: 14px;
  --titlebar-button-spacing: 5px;
  --titlebar-button-end-spacing: 5px;
  margin-inline-start: 3px;
}

.titlebar-button {
  &.titlebar-close {
    --window-button-color: rgb(233, 82, 74);
    --window-button-color-active: rgb(186, 66, 59);
  }
  &.titlebar-min {
    --window-button-color: rgb(241, 174, 27);
    --window-button-color-active: rgb(193, 139, 22);
  }
  &:is(.titlebar-max, .titlebar-restore) {
    --window-button-color: rgb(89, 200, 55);
    --window-button-color-active: rgb(71, 160, 44);
  }

  > .toolbarbutton-icon,
  &:hover > .toolbarbutton-icon {
    transition: none;
    background-color: var(--window-button-color);
    background-size: 10px;
    color: rgba(0, 0, 0, 0.6);
  }

  &:hover:active > .toolbarbutton-icon {
    background-color: var(--window-button-color-active);
  }

  /* the signs in the buttons show when the mouse is on them */
  &:not(:hover) > .toolbarbutton-icon {
    background-image: none;
  }

  &:not(:hover) > .toolbarbutton-icon:-moz-window-inactive {
    background-color: light-dark(rgb(206, 206, 206), rgb(93, 93, 93));
  }
}
'''
open(d + f, 'w').write(s); print('patched', f)
# 4. layers with a mask were switched off because their colours were wrong; with one pixel order in Skia they work (long tab titles fade out again)
f = 'gfx/2d/DrawTargetSkia.cpp'; s = open(d + f).read(); i = s.index('#if MOZ_BIG_ENDIAN\n  // Pushing a layer'); j = s.index('#endif\n', i) + 7; open(d + f, 'w').write(s[:i] + s[j:]); print('patched', f)
