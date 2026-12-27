# SPDX-License-Identifier: MIT
# make K=<kernel tree> RHD=<radeonhd src directory> O=<output directory>   (radeonhd: gitlab.freedesktop.org/xorg/driver/xf86-video-radeonhd)
K   ?= $(CURDIR)/../../../build/linux-vlot
RHD ?= $(CURDIR)/../../../build/vrijbios-bron/src/src
O   ?= /tmp/vrijbios-test
# CC=powerpc64-linux-gnu-gcc X=-static: big-endian, to run with qemu-ppc64
ifeq ($(origin CC),default)
CC := gcc
endif
X   ?=
T   := $(CURDIR)
R   := $(K)/drivers/gpu/drm/radeon
# whole, unmodified kernel files
KFILES := atom atombios_crtc atombios_encoders radeon_atombios radeon_encoders radeon_clocks rs600 rv515
RFILES := rhd_pll rhd_crtc rhd_tmds rhd_lvtma rhd_dac
KFLAGS := -std=gnu11 -O1 -g -w -fms-extensions -I$(T)/kstub -I$(O)/inc -I$(R) -I$(T)
RFLAGS := -std=gnu11 -O1 -g -w -fcommon -I$(T)/rhdstub -I$(RHD) -I$(T)
OBJS := $(KFILES:%=$(O)/%.o) $(RFILES:%=$(O)/%.o) $(O)/extracted.o $(O)/kernel_side.o $(O)/rhd_side.o $(O)/model.o

all: $(O)/test $(O)/predict $(O)/offsets
$(O)/inc/.done: mkstubs.sh
	rm -rf $(O)/inc; mkdir -p $(O)/inc; ./mkstubs.sh $(K) $(O)/inc; touch $@
$(KFILES:%=$(O)/%.o): $(O)/%.o: $(R)/%.c $(O)/inc/.done kstub/kstub.h
	$(CC) $(KFLAGS) -c $< -o $@
$(RFILES:%=$(O)/%.o): $(O)/%.o: $(RHD)/%.c rhdstub/xf86.h
	$(CC) $(RFLAGS) -c $< -o $@
$(O)/extracted.c: extract.py extracted_head.c Makefile
	{ cat extracted_head.c; python3 -I extract.py \
	  $(R)/radeon_display.c:avivo_reduce_ratio,avivo_get_fb_ref_div,radeon_compute_pll_avivo,is_hdtv_mode,radeon_crtc_scaling_mode_fixup,radeon_update_display_priority \
	  $(R)/radeon_device.c:cail_pll_read,cail_pll_write,cail_mc_read,cail_mc_write,cail_reg_write,cail_reg_read,cail_ioreg_write,cail_ioreg_read,radeon_update_bandwidth_info,radeon_atombios_fini,radeon_atombios_init \
	  $(R)/rs690.c:rs690_line_buffer_adjust \
	  $(R)/radeon_bios.c:radeon_pmac_request_bios,radeon_pmac_read_bios,radeon_get_bios; } > $@
$(O)/extracted.o: $(O)/extracted.c $(O)/inc/.done kstub/kstub.h
	$(CC) $(KFLAGS) -c $< -o $@
$(O)/kernel_side.o: kernel_side.c model.h $(O)/inc/.done kstub/kstub.h
	$(CC) $(KFLAGS) -c $< -o $@
$(O)/rhd_side.o: rhd_side.c model.h rhdstub/xf86.h
	$(CC) $(RFLAGS) -c $< -o $@
$(O)/model.o $(O)/test.o $(O)/predict.o: $(O)/%.o: %.c model.h
	$(CC) -std=gnu11 -O1 -g -Wall -Wno-missing-braces -c $< -o $@
# functions of other chips stay unresolved; reaching one would crash the test
$(O)/test $(O)/predict: %: %.o $(OBJS)
	$(CC) $(X) -no-pie -Wl,--wrap=atom_execute_table -Wl,--unresolved-symbols=ignore-all $< $(OBJS) -lm -o $@
$(O)/offsets: offsets.c $(O)/inc/.done kstub/kstub.h
	$(CC) $(X) $(KFLAGS) $< -o $@
