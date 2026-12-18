#include <stdio.h>

#include "cosim.h"
#include "main.h"

int test(amba_fbd_iface_t *iface)
{
	// The hardware ID must match the bus ID in the generated C code.
	uint32_t id;
	if (amba_fbd_read(main_ID, &id))
		return 1;
	if (id != amba_fbd_main_ID) {
		fprintf(stderr, "read wrong ID %x, expecting %x\n", id, amba_fbd_main_ID);
		return 1;
	}

	// The HDL and C code must share the same generation timestamp.
	uint32_t timestamp;
	if (amba_fbd_read(main_TIMESTAMP, &timestamp))
		return 1;
	if (timestamp != amba_fbd_main_TIMESTAMP) {
		fprintf(stderr, "read wrong TIMESTAMP %x, expecting %x\n", timestamp, amba_fbd_main_TIMESTAMP);
		return 1;
	}

	return 0;
}
