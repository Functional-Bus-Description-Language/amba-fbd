#ifndef COSIM_H
#define COSIM_H

#include "amba_fbd.h"

#define AMBA_FBD_IFACE iface

// Each testbench returns zero on success and a nonzero value on failure.
int test(amba_fbd_iface_t *iface);

#endif // COSIM_H
