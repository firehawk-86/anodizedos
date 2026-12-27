#!/bin/bash
# js153.sh: only the JavaScript engine of Firefox 153 ESR with the G5 JIT (patches from runlevel5/firefox-ppc64); objdir build/ff153/objjs. Run in the poweros-firefox container.
set -e; cd /work/build/ffsrc; S=/work/build/ffsrc/sysroot; T=powerpc64-linux-gnu; mkdir -p /opt/w /work/build/ff153/state; printf '#!/bin/sh\nexport PKG_CONFIG_SYSROOT_DIR=%s PKG_CONFIG_LIBDIR=%s/usr/lib/%s/pkgconfig:%s/usr/share/pkgconfig\nexec /usr/bin/pkg-config "$@"\n' $S $S $T $S > /opt/w/pkg-config; chmod +x /opt/w/pkg-config
export PATH=/opt/rust/bin:$PATH MOZBUILD_STATE_PATH=/work/build/ff153/state MOZ_NOSPAM=1 MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE=none PYTHONDONTWRITEBYTECODE=1 MOZCONFIG=/work/build/ff153/mozconfig-js HOME=/work/build/ffsrc/home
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
$(for o in ${EXTRA---enable-jit}; do echo "ac_add_options $o"; done)
export CC=$T-gcc-15 CXX=$T-g++-15 HOST_CC=gcc-15 HOST_CXX=g++-15
export AR=$T-ar RANLIB=$T-ranlib STRIP=$T-strip OBJCOPY=$T-objcopy READELF=$T-readelf NM=$T-nm
export PKG_CONFIG=/opt/w/pkg-config
export LDFLAGS="${LINKX:-}"
export RUSTFLAGS="-Ctarget-cpu=970"
mk_add_options MOZ_OBJDIR=/work/build/ff153/${OBJ:-objjs}
mk_add_options MOZ_PARALLEL_BUILD=${JOBS:-10}
M
cd /work/build/ff153/src; ./mach build; ls -la ../${OBJ:-objjs}/dist/bin/js; echo "js done"
