#include "cosim.h"
#include "main.h"

int test(amba_fbd_iface_t *iface)
{
	bool enabled;
	uint16_t count;
	uint64_t triggers;
	const uint64_t edges = (UINT64_C(1) << 32) | (UINT64_C(1) << 31) | 1;

	// Start all inputs low so the first assertion produces a rising edge.
	if (amba_fbd_write(main_alarm_trigger, 0) ||
	    amba_fbd_write(main_unmasked_trigger, 0) ||
	    amba_fbd_write(main_events_trigger, 0))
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

	// Trigger events across the register boundary, then mask only event 31.
	if (amba_fbd_main_events_enable(iface, 0) ||
	    amba_fbd_main_events_enable(iface, 31) ||
	    amba_fbd_main_events_enable(iface, 32) ||
	    amba_fbd_main_events_is_enabled(iface, 31, &enabled) || !enabled ||
	    amba_fbd_write(main_events_trigger, edges) ||
	    amba_fbd_read(main_events_trigger, &triggers) || triggers != edges ||
	    amba_fbd_write(main_events_trigger, 0) ||
	    amba_fbd_main_events_disable(iface, 31) ||
	    amba_fbd_main_events_is_enabled(iface, 31, &enabled) || enabled ||
	    amba_fbd_main_events_is_enabled(iface, 0, &enabled) || !enabled ||
	    amba_fbd_main_events_is_enabled(iface, 32, &enabled) || !enabled)
		return 1;

	// Only events 0 and 32 should count the second edge.
	if (amba_fbd_write(main_events_trigger, edges) ||
	    amba_fbd_main_events_cnt_read(iface, 0, &count) || count != 2 ||
	    amba_fbd_main_events_cnt_read(iface, 31, &count) || count != 1 ||
	    amba_fbd_main_events_cnt_read(iface, 32, &count) || count != 2)
		return 1;

	// Index 33 is one past the last valid event.
	if (amba_fbd_main_events_enable(iface, 33) >= 0 ||
	    amba_fbd_main_events_disable(iface, 33) >= 0 ||
	    amba_fbd_main_events_is_enabled(iface, 33, &enabled) >= 0)
		return 1;

	return 0;
}
