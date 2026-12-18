#include <stdio.h>
#include <stdlib.h>

#include "cosim.h"
#include "main.h"

int test(amba_fbd_iface_t *iface)
{
	// A seven-bit value must survive a configuration write and read.
	const uint8_t val = rand() & 0x7F;
	uint8_t cfg;
	if (amba_fbd_write(main_cfg, val) || amba_fbd_read(main_cfg, &cfg))
		return 1;
	if (cfg != val) {
		fprintf(stderr, "read wrong value from cfg %d, expecting %d\n", cfg, val);
		return 1;
	}

	// The status input is wired to the configuration output in the HDL.
	uint8_t st;
	if (amba_fbd_read(main_st, &st))
		return 1;
	if (st != val) {
		fprintf(stderr, "read wrong value from st %d, expecting %d\n", st, val);
		return 1;
	}

	return 0;
}
