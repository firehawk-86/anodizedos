#!/bin/bash
# ff153-cross.sh [configure|build|package]: Firefox 153 ESR with the G5 JIT (patches of runlevel5/firefox-ppc64) for the G5 (970, AltiVec), cross-compiled on the PC; compilers from src/firefox-image.sh, libraries from src/firefox-sysroot.sh
set -e; cd /work/build/ffsrc; S=/work/build/ffsrc/sysroot; [ -d $S/usr/include ] || { mkdir -p $S; tar xf sysroot.tar -C $S; ln -sfn usr/lib $S/lib; [ -e $S/lib64 ] || ln -sfn usr/lib64 $S/lib64; }
T=powerpc64-linux-gnu; mkdir -p /opt/w /work/build/ff153/home; printf '#!/bin/sh\nexport PKG_CONFIG_SYSROOT_DIR=%s PKG_CONFIG_LIBDIR=%s/usr/lib/%s/pkgconfig:%s/usr/share/pkgconfig\nexec /usr/bin/pkg-config "$@"\n' $S $S $T $S > /opt/w/pkg-config; chmod +x /opt/w/pkg-config
export PATH=/opt/rust/bin:$PATH MOZBUILD_STATE_PATH=/work/build/ff153/state MOZ_NOSPAM=1 MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE=none PYTHONDONTWRITEBYTECODE=1 MOZCONFIG=/work/build/ff153/mozconfig HOME=/work/build/ff153/home; mkdir -p $MOZBUILD_STATE_PATH $HOME
export SWGL_CLANG=clang++ SWGL_CLANG_FLAGS="--target=powerpc64-linux-gnu --sysroot=$S --gcc-install-dir=/usr/lib/gcc-cross/powerpc64-linux-gnu/15 -mcpu=970 -maltivec -O2 -fPIC -ffunction-sections -DNDEBUG -w"  # must be in the real environment: mach drops it from the mozconfig
cat > $MOZCONFIG <<M
ac_add_options --enable-application=browser
ac_add_options --target=powerpc64-unknown-linux-gnu
ac_add_options --with-sysroot=$S
ac_add_options --enable-release
ac_add_options --enable-default-toolkit=cairo-gtk3
ac_add_options --with-branding=browser/branding/anode
ac_add_options --with-system-zlib
ac_add_options --with-system-ffi
ac_add_options --with-system-libevent
ac_add_options --with-system-nspr
ac_add_options --with-system-nss
ac_add_options --with-system-libvpx
ac_add_options --with-system-jpeg
ac_add_options --disable-updater
ac_add_options --disable-crashreporter
ac_add_options --disable-tests
ac_add_options --disable-debug-symbols
ac_add_options --disable-bootstrap
ac_add_options --enable-js-shell
ac_add_options --enable-jit
ac_add_options --with-unsigned-addon-scopes=app,system
ac_add_options --allow-addon-sideload
ac_add_options --enable-alsa
ac_add_options --enable-pulseaudio
ac_add_options --without-wasm-sandboxed-libraries
ac_add_options --enable-linker=bfd
ac_add_options --enable-optimize="-O2 -mcpu=970 -mtune=970 -maltivec"
export CC=$T-gcc-15 CXX=$T-g++-15 HOST_CC=gcc-15 HOST_CXX=g++-15
export AR=$T-ar RANLIB=$T-ranlib STRIP=$T-strip OBJCOPY=$T-objcopy READELF=$T-readelf NM=$T-nm
export CBINDGEN=/usr/bin/cbindgen
export PKG_CONFIG=/opt/w/pkg-config
export RUSTFLAGS="-Ctarget-cpu=970"
export MOZILLA_OFFICIAL=1 MOZ_APP_REMOTINGNAME=firefox
mk_add_options MOZ_OBJDIR=/work/build/ff153/obj
mk_add_options MOZ_PARALLEL_BUILD=${JOBS:-12}
M
cd /work/build/ff153/src; [ -e /work/build/ffsrc/src/debian/google.key ] && sed -i '/^ac_add_options --with-branding/a ac_add_options --with-google-location-service-api-keyfile=/work/build/ffsrc/src/debian/google.key\nac_add_options --with-google-safebrowsing-api-keyfile=/work/build/ffsrc/src/debian/google.key' $MOZCONFIG
case $1 in configure) ./mach configure;; build) ./mach build;; package) ./mach package;; esac; echo "firefox $1 done"
