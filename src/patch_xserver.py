#!/usr/bin/python3
"""PowerOS fixes for the X server; argument: source directory"""
import sys
def sub(f, a, b):
    p = sys.argv[1] + "/" + f; s = open(p).read(); assert s.count(a) == 1, (f, s.count(a)); open(p, "w").write(s.replace(a, b)); print("patched", f)
# opening a window with a visual that RENDER does not know crashed the server (NULL format)
sub("composite/compalloc.c", "    pPixmap->screen_x = x;\n    pPixmap->screen_y = y;\n\n    if (pParent->drawable.depth == pWin->drawable.depth) {",
"""    pPixmap->screen_x = x;
    pPixmap->screen_y = y;

    /* A window can have a GLX visual without a matching RENDER format. */
    if (pParent->drawable.depth != pWin->drawable.depth &&
        (!PictureWindowFormat(pParent) || !PictureWindowFormat(pWin)))
        return pPixmap;

    if (pParent->drawable.depth == pWin->drawable.depth) {""")
# the same missing format, when the server copies such a window to the screen
sub("composite/compwindow.c", "    RegionPtr pRegion = DamageRegion(cw->damage);\n    PicturePtr pSrcPicture = CreatePicture(0, &pSrcPixmap->drawable,\n                                           pSrcFormat,\n                                           0, 0,\n                                           serverClient,\n                                           &error);\n    XID subwindowMode = IncludeInferiors;\n    PicturePtr pDstPicture = CreatePicture(0, &pParent->drawable,\n                                           pDstFormat,\n                                           CPSubwindowMode,\n                                           &subwindowMode,\n                                           serverClient,\n                                           &error);\n",
"""    RegionPtr pRegion = DamageRegion(cw->damage);
    XID subwindowMode = IncludeInferiors;
    PicturePtr pSrcPicture, pDstPicture;

    if (!pSrcFormat || !pDstFormat) {
        DamageEmpty(cw->damage);
        return;
    }
    pSrcPicture = CreatePicture(0, &pSrcPixmap->drawable, pSrcFormat, 0, 0,
                                serverClient, &error);
    pDstPicture = CreatePicture(0, &pParent->drawable, pDstFormat,
                                CPSubwindowMode, &subwindowMode,
                                serverClient, &error);
""")
# Mesa's software driver describes 8888 configs in memory order; on big-endian that is the reverse of an X pixel value.
# The pixels themselves are right (tests/glkleur.py). The r300 driver reports them correctly, so only turn masks that then fit the screen.
sub("glx/glxscreens.c", "    pGlxScreen->numFBConfigs = i;\n",
"""    pGlxScreen->numFBConfigs = i;

#if X_BYTE_ORDER == X_BIG_ENDIAN
    for (i = 0; i < pScreen->numVisuals; i++)
        if (pScreen->visuals[i].vid == pScreen->rootVisual)
            break;
    for (m = pGlxScreen->fbconfigs; m != NULL && i < pScreen->numVisuals; m = m->next) {
        VisualPtr root = &pScreen->visuals[i];

        if (m->redBits == 8 && m->greenBits == 8 && m->blueBits == 8 &&
            m->redMask != root->redMask &&
            __builtin_bswap32(m->redMask) == root->redMask &&
            __builtin_bswap32(m->blueMask) == root->blueMask) {
            m->redMask = __builtin_bswap32(m->redMask);
            m->greenMask = __builtin_bswap32(m->greenMask);
            m->blueMask = __builtin_bswap32(m->blueMask);
            m->alphaMask = __builtin_bswap32(m->alphaMask);
        }
    }
#endif
""")
sub("glx/glxscreens.c", "#include <os.h>\n", "#include <os.h>\n#include <X11/Xarch.h>\n")
# no window visuals in a channel order that the screen (and so RENDER and every compositor) does not have
sub("glx/glxscreens.c", "        /* if it can't, fix up the fbconfig to not advertise window support */\n        if (i == pScreen->numVisuals)\n",
"""        /* if it can't, fix up the fbconfig to not advertise window support */
        if (i == pScreen->numVisuals ||
            (config->redBits == 8 && pScreen->visuals[i].bitsPerRGBValue == 8 &&
             config->redMask != pScreen->visuals[i].redMask))
""")
