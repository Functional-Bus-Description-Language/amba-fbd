#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#include "cosim.h"
#include "cosim_iface.h"

int main(int argc, char *argv[])
{
	if (argc != 3) {
		fprintf(stderr, "Usage: %s WRITE_FIFO READ_FIFO\n", argv[0]);
		return 1;
	}

	cosim_iface_init(argv[1], argv[2], NULL);
	amba_fbd_iface_t iface = cosim_iface_iface();
	srand(time(NULL));

	int status = test(&iface) != 0;
	cosim_iface_end(status);
	return status;
}
