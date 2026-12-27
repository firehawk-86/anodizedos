#!/usr/bin/python3 -I
"""patch_hoeken.py SRCDIR: blue lower corners of a Firefox window that is not maximised (dark theme).
The software compositor calls every tile of an opaque surface opaque, also when the surface has rounded corners. The widget then does not clear the corners before
the new picture, and what is still there is the previous picture, already turned into the byte order of the screen: the alpha of the window shadow shows as blue.
(On little-endian machines the shadow only gets darker with every picture.) Repair: leave the corners out of the opaque list."""
import sys
f = sys.argv[1] + '/gfx/wr/webrender/src/compositor/sw_compositor.rs'; s = open(f).read()
if 'push_opaque_rects' in s: print('already patched'); raise SystemExit
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
r("""    // Returns true if a given rect in device space is affected by this clip
    fn affects_rect(""", """    // Add the parts of an opaque rect that stay opaque with this clip: everything
    // except the squares around the rounded corners, which must be cleared.
    fn push_opaque_rects(&self, rect: &DeviceIntRect, out: &mut Vec<DeviceIntRect>) {
        if !self.affects_rect(rect) {
            out.push(*rect);
            return;
        }
        let (min, max, radii) = (self.rect.min, self.rect.max, &self.radii);
        let top = min.y + radii.top_left.max(radii.top_right);
        let bottom = (max.y - radii.bottom_left.max(radii.bottom_right)).max(top);
        for part in [
            DeviceIntRect::new(
                DeviceIntPoint::new(min.x + radii.top_left, min.y),
                DeviceIntPoint::new(max.x - radii.top_right, top),
            ),
            DeviceIntRect::new(
                DeviceIntPoint::new(min.x, top),
                DeviceIntPoint::new(max.x, bottom),
            ),
            DeviceIntRect::new(
                DeviceIntPoint::new(min.x + radii.bottom_left, bottom),
                DeviceIntPoint::new(max.x - radii.bottom_right, max.y),
            ),
        ] {
            if let Some(part) = part.intersection(rect) {
                if !part.is_empty() {
                    out.push(part);
                }
            }
        }
    }

    // Returns true if a given rect in device space is affected by this clip
    fn affects_rect(""")
r("""                    if let Some(rect) = tile.overlap_rect(surface, transform, clip_rect) {
                        opaque_rects.push(rect);
                    }
""", """                    if let Some(rect) = tile.overlap_rect(surface, transform, clip_rect) {
                        surface.rounded_clip.push_opaque_rects(&rect, &mut opaque_rects);
                    }
""")
open(f, 'w').write(s); print('patched')
