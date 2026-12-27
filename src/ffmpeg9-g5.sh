#!/bin/bash
# ffmpeg9-g5.sh (in poweros-build): the same FFmpeg 9.1 as Debian's (libavcodec 63, libavutil 61, libswscale 10, libswresample 7), but for the G5 with AltiVec.
# Debian's ppc64 build has no AltiVec at all (measured 2026-12-23: 20 fps against 29 fps in 1080p H.264). Only mpv and VLC use these, from /usr/lib/poweros-video.
set -e; S=/tmp/ff9; Y=/work/build/ffsrc/sysroot; O=${O:-/work/build/ffmpeg9/lib}; rm -rf $S; cp -r /work/build/ffmpeg9/ffmpeg-9.1 $S; /work/src/powervlc/pas-toe.sh $S "0004-ppc|0008-ppc|0009-ppc"; /work/src/ffmpeg-train.sh $S; cd $S  # without the three that were tuned for the G4 (36 fps against 35 on the G5)
# only dav1d and zlib come from the G5's own files; the C library comes with the cross compiler
X=/tmp/ffdeps; rm -rf $X; mkdir -p $X/lib $X/include $X/pc; cp -r $Y/usr/include/{zlib.h,zconf.h} $X/include/; for d in $Y/usr/include $Y/usr/include/powerpc64-linux-gnu /work/build/ffsrc/obj/dist/include; do [ -d $d/dav1d ] && { cp -rL $d/dav1d $X/include/; break; }; done
for l in dav1d z; do f=$(ls $Y/usr/lib/powerpc64-linux-gnu/lib$l.so.*.*.* | head -1); cp $f $X/lib/; n=$(powerpc64-linux-gnu-objdump -p $f | awk '/SONAME/{print $2}'); ln -sf $(basename $f) $X/lib/$n; ln -sf $n $X/lib/lib$l.so; done
V=$(basename $(ls $X/lib/libdav1d.so.*.*.*) | sed 's/libdav1d.so.//'); printf 'Name: dav1d\nDescription: AV1\nVersion: 1.5.0\nLibs: -L%s/lib -ldav1d\nCflags: -I%s/include\n' $X $X > $X/pc/dav1d.pc
printf '#!/bin/sh\ncase "$*" in --version) echo 1.8; exit 0;; *dav1d*) ;; *) exit 1;; esac\ncase "$*" in *--modversion*) echo 1.5.0;; *--cflags*) echo -I%s/include;; *--libs*) echo -L%s/lib -ldav1d;; esac\n' $X $X > $X/pkg; chmod +x $X/pkg  # there is no pkg-config in the build container
./configure --prefix=/usr --libdir=/usr/lib/poweros-video --arch=ppc64 --cpu=970 --enable-cross-compile --cross-prefix=powerpc64-linux-gnu- --pkg-config=$X/pkg --target-os=linux \
 --enable-gpl --enable-shared --disable-static --disable-doc --disable-programs --disable-avdevice --disable-avfilter --disable-network --disable-vsx --enable-altivec --disable-autodetect --enable-zlib --enable-libdav1d \
 --disable-stripping \
 --extra-cflags="-O3 -mcpu=970 -mtune=970 -maltivec -falign-functions=32 -falign-loops=32 -falign-jumps=32 -fno-stack-protector -isystem $X/include" --extra-ldflags="-L$X/lib -Wl,-rpath-link,$X/lib -Wl,-rpath,/usr/lib/poweros-video" "$@" > conf.log 2>&1 || { tail -5 conf.log; tail -12 ffbuild/config.log | cut -c1-300; exit 1; }
grep -E 'HAVE_(ALTIVEC|FAST_UNALIGNED|BIGENDIAN) |CONFIG_(LIBDAV1D|ZLIB) ' config.h | tr '\n' ' '
nice -n 12 make -j${J:-14} > make.log 2>&1 || { grep -m8 -iE 'error|undefined' make.log; exit 1; }
rm -rf $O; mkdir -p $O; for l in avcodec avutil swscale swresample; do f=$(ls lib$l/lib$l.so.[0-9]* | head -1); powerpc64-linux-gnu-strip --strip-unneeded -o $O/$(powerpc64-linux-gnu-objdump -p $f | sed -n "s/.*SONAME *//p") $f; done; ls -la $O
