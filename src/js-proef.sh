#!/bin/bash
# js-proef.sh: only the JavaScript engine, by default with the portable baseline interpreter (PBL) and its ready-made inline caches (EXTRA= : without, as in our Firefox); objdir build/ffsrc/objjs. Run in the poweros-firefox container.
set -e; cd /work/build/ffsrc; S=/work/build/ffsrc/sysroot; T=powerpc64-linux-gnu; mkdir -p /opt/w; printf '#!/bin/sh\nexport PKG_CONFIG_SYSROOT_DIR=%s PKG_CONFIG_LIBDIR=%s/usr/lib/%s/pkgconfig:%s/usr/share/pkgconfig\nexec /usr/bin/pkg-config "$@"\n' $S $S $T $S > /opt/w/pkg-config; chmod +x /opt/w/pkg-config
export PATH=/opt/rust/bin:$PATH MOZBUILD_STATE_PATH=/work/build/ffsrc/state MOZ_NOSPAM=1 MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE=none PYTHONDONTWRITEBYTECODE=1 MOZCONFIG=/work/build/ffsrc/mozconfig-js HOME=/work/build/ffsrc/home
cat > $MOZCONFIG <<M
ac_add_options --enable-application=js
ac_add_options --target=powerpc64-unknown-linux-gnu
ac_add_options --with-sysroot=$S
ac_add_options --enable-release
ac_add_options --with-system-zlib
ac_add_options --with-system-nspr
ac_add_options --disable-tests
ac_add_options --disable-debug-symbols
ac_add_options --disable-bootstrap
ac_add_options --enable-linker=bfd
ac_add_options --enable-optimize="${OPT:--O2 -mcpu=970 -mtune=970 -maltivec}"
$(for o in ${EXTRA---enable-portable-baseline-interp --enable-portable-baseline-interp-force --enable-aot-ics --enable-aot-ics-force}; do echo "ac_add_options $o"; done)
export CC=$T-gcc-15 CXX=$T-g++-15 HOST_CC=gcc-15 HOST_CXX=g++-15
export AR=$T-ar RANLIB=$T-ranlib STRIP=$T-strip OBJCOPY=$T-objcopy READELF=$T-readelf NM=$T-nm
export PKG_CONFIG=/opt/w/pkg-config
export LDFLAGS="${LINKX:-}"
export RUSTFLAGS="-Ctarget-cpu=970"
mk_add_options MOZ_OBJDIR=/work/build/ffsrc/${OBJ:-objjs}
mk_add_options MOZ_PARALLEL_BUILD=${JOBS:-10}
M
cd src; ./mach build; ls -la ../${OBJ:-objjs}/dist/bin/js; echo "js done"
