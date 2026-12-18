package csync

import (
	"fmt"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/args"
	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/c"
	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/utils"
)

func genConfig(cfg *fn.Config, blk *fn.Block, hFmts *BlockHFormatters, cFmts *BlockCFormatters) {
	switch cfg.Access.Type {
	case "SingleOneReg":
		genConfigSingleOneReg(cfg, blk, hFmts, cFmts)
	case "SingleNRegs":
		genConfigSingleNRegs(cfg, blk, hFmts, cFmts)
	default:
		panic("unimplemented")
	}
}

func genConfigSingleNRegs(cfg *fn.Config, blk *fn.Block, h *BlockHFormatters, src *BlockCFormatters) {
	if cfg.Width > 64 {
		panic("unimplemented")
	}
	acs := cfg.Access
	addr := acs.StartAddr
	if !args.CSync.OffsetAddr {
		addr += blk.StartAddr()
	}

	prefix := "int amba_fbd_" + h.BlockName + "_" + cfg.Name
	typ := c.WidthToWriteType(cfg.Width).String()
	read := prefix + "_read(amba_fbd_iface_t * const iface, " + typ + " * const data)"
	write := prefix + "_write(amba_fbd_iface_t * const iface, const " + typ + " data)"
	h.Code += fmt.Sprintf("\n%s;\n%s;\n", read, write)

	// Access words in order so the final write commits an atomic config.
	rd := fmt.Sprintf("\n%s\n{\n\t%s value = 0;\n\tuint%d_t word;\n\tint err;\n", read, typ, busWidth)
	wr := fmt.Sprintf("\n%s\n{\n\tint err;\n", write)
	bit := acs.StartBit
	for shift := int64(0); shift < cfg.Width; addr++ {
		width := min(acs.RegWidth-bit, cfg.Width-shift)
		mask := utils.Uint64Mask(0, width-1)
		rd += fmt.Sprintf(`	err = iface->read(iface, %d, &word);
	if (err)
		return err;
	value |= (%s)((word >> %d) & 0x%x) << %d;
`, addr, typ, bit, mask, shift)
		wr += fmt.Sprintf(`	err = iface->write(iface, %d, ((data >> %d) & 0x%x) << %d);
	if (err)
		return err;
`, addr, shift, mask, bit)
		shift += width
		bit = 0
	}
	src.Code += rd + "\t*data = value;\n\treturn 0;\n}\n" + wr + "\treturn 0;\n}\n"
}

func genConfigSingleOneReg(cfg *fn.Config, blk *fn.Block, hFmts *BlockHFormatters, cFmts *BlockCFormatters) {
	rType := c.WidthToReadType(cfg.Width)
	wType := c.WidthToWriteType(cfg.Width)

	readSignature := fmt.Sprintf(
		"int amba_fbd_%s_%s_read(amba_fbd_iface_t * const iface, %s const data)",
		hFmts.BlockName, cfg.Name, rType.String(),
	)
	writeSignature := fmt.Sprintf(
		"int amba_fbd_%s_%s_write(amba_fbd_iface_t * const iface, %s const data)",
		hFmts.BlockName, cfg.Name, wType.String(),
	)

	hFmts.Code += fmt.Sprintf("\n%s;\n%s;\n", readSignature, writeSignature)

	acs := cfg.Access
	addr := acs.StartAddr
	if !args.CSync.OffsetAddr {
		addr += blk.StartAddr()
	}

	cFmts.Code += fmt.Sprintf("\n%s\n{\n", readSignature)
	if readType.Typ() != "ByteArray" && rType.Typ() != "ByteArray" {
		if busWidth == cfg.Width {
			cFmts.Code += fmt.Sprintf(
				"\treturn iface->read(iface, %d, data);\n};\n", addr,
			)
		} else {
			cFmts.Code += fmt.Sprintf(`	%s aux;
	const int err = iface->read(iface, %d, &aux);
	if (err)
		return err;
	*data = (aux >> %d) & 0x%x;
	return 0;
};
`, readType.Depointer().String(), addr, acs.StartBit, utils.Uint64Mask(acs.StartBit, acs.EndBit),
			)
		}
	} else {
		panic("unimplemented")
	}

	cFmts.Code += fmt.Sprintf("\n%s\n{\n", writeSignature)
	if readType.Typ() != "ByteArray" && rType.Typ() != "ByteArray" {
		if busWidth == cfg.Width {
			cFmts.Code += fmt.Sprintf(
				"\treturn iface->write(iface, %d, data);\n};\n", addr,
			)
		} else {
			cFmts.Code += fmt.Sprintf(
				"	return iface->write(iface, %d, (data << %d));\n};", addr, acs.StartBit,
			)
		}
	} else {
		panic("unimplemented")
	}
}
