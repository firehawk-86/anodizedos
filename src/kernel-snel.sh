#!/bin/bash
# kernel-snel.sh: the lighter kernel (2026-12-23), in its own copy of the source so the kernel that is on the stick stays as it is. Run on the PC from ~/Work/poweros.
# off: things a G5 has no use for or that only report: full dynticks + exact cputime accounting (work at every system call), clearing every new page twice, NUMA, KVM, function tracer, list debugging, UBSAN (reports only, UBSAN_TRAP was not set).
# stays on: hardened usercopy, stack protector, zeroed stack variables, list hardening.
cd "$(dirname "$0")/.."; [ -d build/linux-snel ] || cp -r --reflink=auto src/linux-7.3.10 build/linux-snel
sed 's#/work/src/linux-7.3.10#/work/build/linux-snel#' src/kbuild.sh > build/kbuild-snel.sh
nice podman run --rm --cpus 7 --name pwr-kern -v $PWD:/work localhost/poweros-build bash -c 'export ARCH=powerpc CROSS_COMPILE=powerpc64-linux-gnu- KBUILD_BUILD_USER=poweros KBUILD_BUILD_HOST=poweros; cd /work/build/linux-snel
# own name: its modules must never mix with those of the kernel on the stick (no MODVERSIONS)
./scripts/config --set-str LOCALVERSION -poweros2 -d NO_HZ_FULL -e NO_HZ_IDLE -d VIRT_CPU_ACCOUNTING_GEN -e TICK_CPU_ACCOUNTING -d INIT_ON_ALLOC_DEFAULT_ON -d NUMA -d NUMA_BALANCING -d VIRTUALIZATION -d KVM -d FUNCTION_TRACER -d FUNCTION_GRAPH_TRACER -d STACK_TRACER -d DEBUG_LIST -d SCHED_STACK_END_CHECK -d UBSAN -e SQUASHFS_EMBEDDED --set-val SQUASHFS_FRAGMENT_CACHE_SIZE 16
make -s olddefconfig; grep -E "^(# )?CONFIG_(NO_HZ_(FULL|IDLE)|VIRT_CPU_ACCOUNTING_GEN|TICK_CPU_ACCOUNTING|INIT_ON_ALLOC_DEFAULT_ON|NUMA|KVM|FUNCTION_TRACER|DEBUG_LIST|UBSAN|LIST_HARDENED|HARDENED_USERCOPY|STACKPROTECTOR_STRONG|DRM_RADEON|EXT4_FS|SATA_SVW|WINDFARM_PM112|SQUASHFS_FRAGMENT_CACHE_SIZE|CPU_FREQ_PMAC64|SND_AOA)[= ]" .config; bash /work/build/kbuild-snel.sh deb'
# squashfs keeps 16 blocks with small files instead of 3 (icons, settings): fewer blocks to unpack again and again when starting from USB (2026-12-24)
mkdir -p build/kernel-snel-deb && mv -f build/linux-image-7.3.10-poweros2+_*.deb build/kernel-snel-deb/ && ls -la build/kernel-snel-deb
