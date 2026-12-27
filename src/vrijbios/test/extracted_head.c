/* prelude for the functions that extract.py copies from the kernel */
#include "kstub.h"
#include <drm/radeon_drm.h>
#include "radeon.h"
#include "radeon_asic.h"
#include "radeon_reg.h"
#include "atom.h"
#include "atom-bits.h"
#include "rs690d.h"

struct firmware { size_t size; const u8 *data; };
int firmware_request_nowarn(const struct firmware **fw, const char *name, struct device *dev);
void release_firmware(const struct firmware *fw);
#define radeon_atrm_get_bios(r) false
#define radeon_acpi_vfct_bios(r) false
#define igp_read_bios_from_vram(r) false
#define radeon_read_bios(r) false
#define radeon_read_disabled_bios(r) false
#define radeon_read_platform_bios(r) false
#define RBIOS8(i) (rdev->bios[i])
#define RBIOS16(i) (RBIOS8(i) | (RBIOS8((i)+1) << 8))
#define machine_is(x) 1
int radeon_disp_priority;
