#!/usr/bin/env python3
"""patch_3d.py RADEONDIR: start the 3D part of a Mac X1900 (R580).

The Mac firmware only brings up the display, so the 3D registers still hold
power-on garbage when radeon takes over, and radeon trusts that the card's own
ROM has set them. Do exactly what the ROM of the PC card does for 3D (its
GPIO writes 0c54/0c5c are left out: a Mac board may use those pins otherwise)."""
import re,sys,os
d=sys.argv[1]
p=os.path.join(d,'r520.c'); s=open(p).read()
s=re.sub(r'#ifdef CONFIG_PPC_PMAC\n/\* PowerOS 3D start.*?#endif /\* PowerOS 3D start \*/\n\n','',s,flags=re.S).replace('#ifdef CONFIG_PPC_PMAC\n\tif (rdev->family == CHIP_R580 && machine_is(powermac))\n\t\tr580_pmac_3d_init(rdev);\n#endif\n','').replace('#ifdef CONFIG_PPC_PMAC\n#include <asm/machdep.h>\n#endif\n','')
a='static void r520_gpu_init(struct radeon_device *rdev)\n{\n'; assert s.count(a)==1
s=s.replace(a,'''#ifdef CONFIG_PPC_PMAC
/* PowerOS 3D start: the Mac firmware leaves the 3D registers at random values */
static void r580_pmac_3d_init(struct radeon_device *rdev)
{
	u32 tmp;

	/* the ROM of the PC card: let the chip number its pipes itself */
	WREG32(R400_GB_PIPE_SELECT, (RREG32(R400_GB_PIPE_SELECT) & 0x3ffff) | (1 << 18));
	WREG32(R300_DST_PIPE_CONFIG, RREG32(R300_DST_PIPE_CONFIG) | R300_PIPE_AUTO_CONFIG);
	r100_gui_wait_for_idle(rdev);
	tmp = RREG32_PLL(0x000D) & ~0x1000f;
	WREG32_PLL(0x000D, tmp | 1 << ((RREG32(R300_DST_PIPE_CONFIG) >> 2) & 3));
	mdelay(1);
	/* fifo sizes, then a soft reset of the 3D pipe */
	WREG32(0x4024, 0xffffffff);
	WREG32(0x429C, 0x400);
	mdelay(1);
	r100_gui_wait_for_idle(rdev);
	WREG32(0x4614, 0x401);
	WREG32(0x208C, 0);

	if (r100_gui_wait_for_idle(rdev))
		dev_warn(rdev->dev, "3D engine not idle after its first start\\n");
	else
		dev_info(rdev->dev, "3D engine started for a Mac card, pipes %08x\\n",
			 RREG32(R400_GB_PIPE_SELECT));
}
#endif /* PowerOS 3D start */

'''+a)
b='\tr420_pipes_init(rdev);\n'; assert s.count(b)==1
s=s.replace(b,'#ifdef CONFIG_PPC_PMAC\n\tif (rdev->family == CHIP_R580 && machine_is(powermac))\n\t\tr580_pmac_3d_init(rdev);\n#endif\n'+b)
c='#include "radeon.h"\n'; assert s.count(c)==1
s=s.replace(c,'#ifdef CONFIG_PPC_PMAC\n#include <asm/machdep.h>\n#endif\n'+c); open(p,'w').write(s); print('patched r520.c')
