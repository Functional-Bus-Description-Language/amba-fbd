#include "cosim.h"
#include "main.h"

int test(amba_fbd_iface_t *iface)
{
	bool enabled;
	uint16_t count;

	// Start all inputs low so the first assertion produces a rising edge.
	if (amba_fbd_write(main_alarm_trigger, 0) ||
	    amba_fbd_write(main_unmasked_trigger, 0))
		return 1;

	// Enabling the alarm while high must not replay a masked edge.
	if (amba_fbd_main_alarm_is_enabled(iface, &enabled) || !enabled ||
	    amba_fbd_main_alarm_disable(iface) ||
	    amba_fbd_main_alarm_is_enabled(iface, &enabled) || enabled ||
	    amba_fbd_write(main_alarm_trigger, 1) ||
	    amba_fbd_main_alarm_enable(iface) ||
	    amba_fbd_main_alarm_is_enabled(iface, &enabled) || !enabled ||
	    amba_fbd_read(main_alarm_cnt, &count) || count != 0)
		return 1;

	// Both scalar IRQs should count each new rising edge exactly once.
	for (int i = 1; i <= 3; i++) {
		if (amba_fbd_write(main_alarm_trigger, 0) ||
		    amba_fbd_write(main_unmasked_trigger, 0) ||
		    amba_fbd_write(main_alarm_trigger, 1) ||
		    amba_fbd_write(main_unmasked_trigger, 1) ||
		    amba_fbd_read(main_alarm_cnt, &count) || count != i ||
		    amba_fbd_read(main_unmasked_cnt, &count) || count != i)
			return 1;
	}

	return 0;
}
