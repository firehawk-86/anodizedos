/* SPDX-License-Identifier: MIT */
/* What will the kernel with our image write, starting from the registers of the
 * real card? usage:
 * predict <image dir> <dump or -> <head 1|2> <crt1|dfp3|crt2|dfp1> <MHz hd hss hse ht vd vss vse vt hpol vpol>
 * Prints the lines "address before after" for registers that change and
 * "address value" for all display registers it knows. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "model.h"

int main(int argc, char **argv)
{
	static uint32_t before[MODEL_REGS];
	static bool in_dump[MODEL_REGS], by_atom[MODEL_REGS];
	struct tmode m = { "given" };
	unsigned a, v;
	char line[256];
	int head, dev, i;
	FILE *f;

	if (argc != 16) {
		fprintf(stderr, "usage: predict <image dir> <dump|-> <head> <crt1|dfp3|crt2|dfp1> MHz hd hss hse ht vd vss vse vt +|- +|-\n");
		return 2;
	}
	model_reset(0);
	if (strcmp(argv[2], "-")) {
		f = fopen(argv[2], "r");
		if (!f)
			return 2;
		while (fgets(line, sizeof(line), f))
			if (sscanf(line, "%4x %8x", &a, &v) == 2 && a < MODEL_REGS * 4 && !(a & 3)) {
				model_regs[a / 4] = v;
				in_dump[a / 4] = true;
			}
		fclose(f);
	}
	model_sync();
	head = atoi(argv[3]) - 1;
	dev = !strcmp(argv[4], "crt1") ? 0 : !strcmp(argv[4], "dfp3") ? 9 : !strcmp(argv[4], "crt2") ? 4 : 3;
	m.clock = atof(argv[5]) * 1000 + 0.5;
	m.hd = atoi(argv[6]); m.hss = atoi(argv[7]); m.hse = atoi(argv[8]); m.ht = atoi(argv[9]);
	m.vd = atoi(argv[10]); m.vss = atoi(argv[11]); m.vse = atoi(argv[12]); m.vt = atoi(argv[13]);
	m.nhsync = argv[14][0] == '-'; m.nvsync = argv[15][0] == '-';
	memcpy(before, model_regs, sizeof(before));
	if (head < 0 || head > 1 || k_load(argv[1]))
		return 1;
	k_set_coherent(true);                   /* the kernel's default */
	/* as in a real start: first everything that is unused off, then the mode */
	k_mc_stop_resume();
	k_disable_unused();
	if (k_setmode(head, dev, &m))
		return 1;
	for (i = 0; i < model_count; i++)
		if (model_log[i].type == EV_WRITE && model_log[i].src == SRC_ATOM)
			by_atom[model_log[i].reg / 4] = true;
	if (getenv("FULL")) {                   /* the whole final state, as dump_regs.py would show it */
		model_regs[0xF8 / 4] = 256 << 20;
		for (i = 0; i < MODEL_REGS; i++)
			printf("%04X %08X\n", i * 4, model_read(i * 4));
		return 0;
	}
	printf("# address before after (t = written by our tables, k = only by the kernel itself)\n");
	for (i = 0; i < MODEL_REGS; i++)
		if (model_regs[i] != before[i])
			printf("%04X %08X %08X %c%s\n", i * 4, before[i], model_regs[i], by_atom[i] ? 't' : 'k',
			       strcmp(argv[2], "-") && !in_dump[i] ? " (not in the dump)" : "");
	return 0;
}
