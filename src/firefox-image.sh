#!/bin/bash
# firefox-image.sh: the container with the compilers for Firefox (cross, runs on the PC)
set -e; export DEBIAN_FRONTEND=noninteractive; V=1.91.1; apt-get update -qq; apt-cache policy g++-15-powerpc64-linux-gnu | sed -n 3p
apt-get install -y -qq --no-install-recommends g++-15-powerpc64-linux-gnu gcc-15-powerpc64-linux-gnu g++-15 gcc-15 clang llvm-dev libclang-dev cbindgen nodejs quickjs python3 python3-venv python3-setuptools m4 zip unzip xz-utils bzip2 curl ca-certificates pkg-config make patch file perl gawk rsync nasm >/dev/null
cd /tmp; for f in rust-$V-x86_64-unknown-linux-gnu rust-std-$V-powerpc64-unknown-linux-gnu; do curl -sfO https://static.rust-lang.org/dist/$f.tar.xz; curl -sfO https://static.rust-lang.org/dist/$f.tar.xz.sha256; sha256sum -c $f.tar.xz.sha256; tar xf $f.tar.xz; ./$f/install.sh --prefix=/opt/rust --without=rust-docs >/dev/null; rm -rf $f*; done; /opt/rust/bin/rustc --version; ls /opt/rust/lib/rustlib; echo "image done"
