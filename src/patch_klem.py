# patch_klem.py SRCDIR: WebRender throws away every drawn tile under a rectangular clip when that clip changes size, also when the part inside the tile stays the same.
# YouTube adds its suggested films one by one; each time the page (and with it the clip around the page) grows and the whole window was drawn again: 130-300 ms on a G5 without a new
# film picture, some 17 times. Now a rectangular clip counts only as far as it lies inside the tile. The same holds for every page that grows while you look at it.
import sys
R = sys.argv[1] + '/gfx/wr/webrender/src/'
def ed(f, *pairs):
    s = open(R + f).read()
    for a, b in pairs:
        if b in s: print('already', f); continue
        assert s.count(a) == 1, (f, s.count(a), a[:70]); s = s.replace(a, b)
    open(R + f, 'w').write(s)
ed('tile_cache/mod.rs', ('''            prim_info.clips.push((clip_instance.handle.uid(), clip_scratch));
''', '''            // A rectangle has no shape of its own: only where its edges cross the
            // tile matters. Not for primitives inside another surface, because a
            // filter there can bring in pixels from outside the tile.
            let clamp_to_tile = on_picture_surface &&
                matches!(clip.item.kind, ClipItemKind::Rectangle { .. });
            prim_info.clips.push((clip_instance.handle.uid(), clip_scratch, clamp_to_tile));
'''))
ed('invalidation/cached_surface.rs', ('''        for &(clip_uid, clip_scratch) in info.clips.iter() {
            dep_count += 1;
            poke_into_vec(
                &PrimitiveDependency::Clip { prim_uid: clip_uid, vert_range: corners_cache.push_verts(clip_scratch, vert_data) },
''', '''        for &(clip_uid, clip_scratch, clamp_to_tile) in info.clips.iter() {
            dep_count += 1;
            // Two corners means that the rectangle is still upright in raster space;
            // the corners of a turned one can not be clamped one by one.
            let vert_range = if clamp_to_tile && clip_scratch.count == 2 {
                corners_cache.push_verts_clamped(clip_scratch, local_raster_rect, vert_data)
            } else {
                corners_cache.push_verts(clip_scratch, vert_data)
            };
            poke_into_vec(
                &PrimitiveDependency::Clip { prim_uid: clip_uid, vert_range },
'''), ('''    /// Per-clip data: (clip intern uid, scratch range for clip corners).
    /// The uid covers the clip's shape/mode; position is captured in the scratch range.
    pub clips: SmallVec<[(ItemUid, VertRange); 4]>,
''', '''    /// Per-clip data: (clip intern uid, scratch range for clip corners, whether
    /// only the part inside the tile matters).
    /// The uid covers the clip's shape/mode; position is captured in the scratch range.
    pub clips: SmallVec<[(ItemUid, VertRange, bool); 4]>,
'''))
