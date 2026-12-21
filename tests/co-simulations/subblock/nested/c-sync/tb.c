#include "cosim.h"
#include "main.h"
#include "blk0.h"
#include "blk1.h"
#include "blk2.h"

// blk2 starts two registers into blk1. Its local offset coincides with blk0's bus address.
_Static_assert(AMBA_FBD_main_START_ADDR == 0, "main starts at zero");
_Static_assert(AMBA_FBD_blk0_START_ADDR == 2, "wrong blk0 address");
_Static_assert(AMBA_FBD_blk1_START_ADDR == 4, "wrong blk1 address");
_Static_assert(AMBA_FBD_blk2_START_ADDR == 6, "wrong nested block address");

int test(amba_fbd_iface_t *iface)
{
	uint32_t value;

	// Writing blk2 last must leave the values in blk0 and blk1 intact.
	if (amba_fbd_write(blk0_cfg, 0x12345678) ||
	    amba_fbd_write(blk1_cfg, 0xAAAAAAAA) ||
	    amba_fbd_write(blk2_cfg, 0x55555555))
		return 1;

	// Each status mirrors the configuration in its own block at the next register.
	if (amba_fbd_read(blk0_st, &value) || value != 0x12345678 ||
	    amba_fbd_read(blk1_st, &value) || value != 0xAAAAAAAA ||
	    amba_fbd_read(blk2_st, &value) || value != 0x55555555)
		return 1;

	return 0;
}
