package csync

import (
	"fmt"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/args"
)

func genIRQEnable(irq *fn.Irq, blk *fn.Block, hFmts *BlockHFormatters, cFmts *BlockCFormatters) {
	acs := irq.EnableAccess
	addr := acs.StartAddr
	if !args.CSync.OffsetAddr {
		addr += blk.StartAddr()
	}

	prefix := "int amba_fbd_" + hFmts.BlockName + "_" + irq.Name
	params := "amba_fbd_iface_t * const iface"
	setup := ""
	addrExpr := fmt.Sprint(addr)
	mask := fmt.Sprintf("0x%x", uint64(1)<<acs.StartBit)
	if irq.IsArray {
		params += ", const size_t idx"
		addrExpr = "addr"
		setup = fmt.Sprintf(`	if (idx >= %d)
		return -1;
	const size_t bit = idx + %d;
	const uintptr_t addr = %d + bit / %d;
	const uint%d_t mask = (uint%[5]d_t)1 << (bit %% %[4]d);
`, irq.Count, acs.StartBit, addr, acs.RegWidth, busWidth)
		mask = "mask"
	}

	read := fmt.Sprintf(`	uint%d_t data;
	const int err = iface->read(iface, %s, &data);
	if (err)
		return err;
`, busWidth, addrExpr)

	emit := func(op, extraParams, body string) {
		sig := prefix + "_" + op + "(" + params + extraParams + ")"
		hFmts.Code += "\n" + sig + ";\n"
		cFmts.Code += "\n" + sig + "\n{\n" + setup + body + "}\n"
	}

	// A scalar has a dedicated register. Array updates preserve the other bits.
	if irq.IsArray {
		emit("enable", "", read+"\treturn iface->write(iface, addr, data | mask);\n")
		emit("disable", "", read+"\treturn iface->write(iface, addr, data & ~mask);\n")
	} else {
		emit("enable", "", fmt.Sprintf("\treturn iface->write(iface, %d, %s);\n", addr, mask))
		emit("disable", "", fmt.Sprintf("\treturn iface->write(iface, %d, 0);\n", addr))
	}
	emit("is_enabled", ", bool * const enabled", read+fmt.Sprintf(`	*enabled = (data & %s) != 0;
	return 0;
`, mask))
}
