# patch_vlek.py SRCDIR: WebRender draws a whole tile (1024x512) again when one thing in it changes, comes or goes; only after 32 of 64 changed frames it looks at smaller pieces.
# That is right for a graphics card, not for a processor that draws by itself. Now the area is exactly that of the parts that differ: equal parts at the begin and the end of
# the list are skipped, what is left counts with its old and its new place. (The parts keep their order, so outside those places nothing can have changed.)
import sys
f = sys.argv[1] + '/gfx/wr/webrender/src/invalidation/quadtree.rs'; s = open(f).read()
a = s.index("                // If the index buffers are of different length, they must be different\n"); z = s.index("    }\n", s.index("*invalidation_reason = Some(InvalidationReason::PrimCount);", a))
z = s.index("            }\n        }\n    }\n", a)
new = '''                let (n0, n1) = (prev_indices.len(), curr_indices.len());
                let mut same = |i: usize, j: usize| -> bool {
                    // Compare the primitives, caching the result in a hash map
                    // to save comparisons in other tree nodes.
                    let key = PrimitiveComparisonKey {
                        prev_index: prev_indices[i],
                        curr_index: curr_indices[j],
                    };
                    *compare_cache
                        .entry(key)
                        .or_insert_with(|| {
                            prim_comparer.compare_prim(
                                &prev_prims[prev_indices[i].0 as usize],
                                &curr_prims[curr_indices[j].0 as usize],
                            )
                        }) == PrimitiveCompareResult::Equal
                };

                // Skip what is equal at both ends of the lists
                let mut first = 0;
                while first < n0 && first < n1 && same(first, first) {
                    first += 1;
                }

                if first < n0 || first < n1 {
                    let mut last = 0;
                    while first + last < n0 && first + last < n1 && same(n0 - 1 - last, n1 - 1 - last) {
                        last += 1;
                    }

                    // Everything outside the old and new places of the primitives in between is
                    // drawn by the same primitives in the same order, so it stays valid.
                    let mut changed: Option<PictureBox2D> = None;
                    let mut add = |rect: &PictureBox2D| {
                        if !rect.is_empty() {
                            changed = Some(changed.map_or(*rect, |c| c.union(rect)));
                        }
                    };
                    for i in first .. n0 - last {
                        // With lists of equal length a pair in between can be equal too
                        if n0 == n1 && i > first && same(i, i) {
                            continue;
                        }
                        add(&prev_prims[prev_indices[i].0 as usize].prim_clip_box);
                        if n0 == n1 {
                            add(&curr_prims[curr_indices[i].0 as usize].prim_clip_box);
                        }
                    }
                    if n0 != n1 {
                        for j in first .. n1 - last {
                            add(&curr_prims[curr_indices[j].0 as usize].prim_clip_box);
                        }
                    }

                    // One pixel more for soft edges
                    let leaf_rect = self.rect;
                    let changed = changed
                        .and_then(|c| c.inflate(1.0, 1.0).round_out().intersection(&leaf_rect))
                        .unwrap_or(leaf_rect);

                    if invalidation_reason.is_none() {
                        *invalidation_reason = Some(if n0 == n1 {
                            InvalidationReason::Content
                        } else {
                            InvalidationReason::PrimCount
                        });
                    }
                    *dirty_rect = changed.union(dirty_rect);
                    *dirty_tracker = *dirty_tracker | 1;
                }
'''
if 'Skip what is equal at both ends' in s: print('already'); sys.exit()
s = s[:a] + new + s[z:]; open(f, 'w').write(s)
