#!/bin/sh
# Give every kernel header the driver includes a file that leads to kstub.h.
# usage: mkstubs.sh <kernel tree> <empty output directory>
set -e
K=$1; O=$2; HERE=$(cd "$(dirname "$0")" && pwd)
R=$K/drivers/gpu/drm/radeon
grep -h '#include <' "$R"/atom.c "$R"/atombios_crtc.c "$R"/atombios_encoders.c "$R"/radeon_atombios.c \
	"$R"/radeon_encoders.c "$R"/radeon_connectors.c "$R"/radeon_display.c "$R"/rs600.c "$R"/rv515.c "$R"/*.h |
	sed 's/.*<\(.*\)>.*/\1/' | sort -u | while read -r h; do
	mkdir -p "$O/$(dirname "$h")"
	echo "#include \"$HERE/kstub/kstub.h\"" > "$O/$h"
done
# these are used as they are
mkdir -p "$O/uapi/drm" "$O/linux" "$O/asm"
cp "$K"/include/uapi/drm/drm_mode.h "$K"/include/uapi/drm/drm_fourcc.h "$O/uapi/drm/"
cp "$K"/include/uapi/drm/radeon_drm.h "$K"/include/drm/drm_fixed.h "$O/drm/"
echo "#include \"$HERE/kstub/kstub.h\"" > "$O/drm/drm.h"
echo "#include \"$HERE/kstub/kstub.h\"" > "$O/uapi/drm/drm.h"
for h in linux/kernel.h linux/math64.h linux/bug.h linux/types.h linux/const.h linux/bits.h linux/wordpart.h; do
	echo "#include \"$HERE/kstub/kstub.h\"" > "$O/$h"; done
printf '#define DRM_COMMAND_BASE 0x40\n#define DRM_IOWR(a,b) 0\n#define DRM_IOW(a,b) 0\n#define DRM_IOR(a,b) 0\n#define DRM_IO(a) 0\n' >> "$O/drm/drm.h"
