#include <stdio.h>
#include <stdlib.h>

#include "cosim.h"
#include "main.h"

int test(amba_fbd_iface_t *iface)
{
	// Both 16-bit arguments must reach the adder in a single register.
	const uint16_t a = rand() & 0xFFFF;
	const uint16_t b = rand() & 0xFFFF;
	printf("calling add with a = %d, b = %d\n", a, b);
	int err = amba_fbd_main_add(iface, a, b);
	if (err) {
		fprintf(stderr, "error calling add function: %d\n", err);
		return 1;
	}

	// The 17-bit result must include any carry from the addition.
	uint32_t result;
	err = amba_fbd_read(main_result, &result);
	if (err) {
		fprintf(stderr, "error reading result: %d\n", err);
		return 1;
	}
	if (a + b != result) {
		fprintf(stderr, "wrong result %u, expecting %d\n", result, a + b);
		return 1;
	}

	return 0;
}
