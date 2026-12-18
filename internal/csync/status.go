package csync

import (
	"fmt"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/args"
	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/c"
	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/utils"
)

func genStatus(st *fn.Status, blk *fn.Block, hFmts *BlockHFormatters, cFmts *BlockCFormatters) {
	switch st.Access.Type {
	case "SingleOneReg":
		genStatusSingleOneReg(st, blk, hFmts, cFmts)
	case "ArrayNInReg":
		genStatusArrayNInReg(st, blk, hFmts, cFmts)
	default:
		panic("unimplemented")
	}
}

func genStatusArrayNInReg(st *fn.Status, blk *fn.Block, h *BlockHFormatters, src *BlockCFormatters) {
	acs := st.Access
	addr := acs.StartAddr
	if !args.CSync.OffsetAddr {
		addr += blk.StartAddr()
	}
	sig := fmt.Sprintf(
		"int amba_fbd_%s_%s_read(amba_fbd_iface_t * const iface, const size_t idx, %s const data)",
		h.BlockName, st.Name, c.WidthToReadType(st.Width),
	)
	h.Code += "\n" + sig + ";\n"
	src.Code += fmt.Sprintf(`
%s
{
	if (idx >= %d)
		return -1;
	uint%d_t word;
	const int err = iface->read(iface, %d + idx / %d, &word);
	if (err)
		return err;
	const size_t shift = %d + (idx %% %[5]d) * %[7]d;
	*data = (word >> shift) & 0x%[8]x;
	return 0;
}
`, sig, st.Count, busWidth, addr, acs.RegWidth/st.Width, acs.StartBit, st.Width, utils.Uint64Mask(0, st.Width-1))
}

func genStatusSingleOneReg(st *fn.Status, blk *fn.Block, hFmts *BlockHFormatters, cFmts *BlockCFormatters) {
	typ := c.WidthToReadType(st.Width)
	signature := fmt.Sprintf(
		"int amba_fbd_%s_%s_read(amba_fbd_iface_t * const iface, %s const data)",
		hFmts.BlockName, st.Name, typ.String(),
	)

	hFmts.Code += fmt.Sprintf("\n%s;\n", signature)

	acs := st.Access
	addr := acs.StartAddr
	if !args.CSync.OffsetAddr {
		addr += blk.StartAddr()
	}

	cFmts.Code += fmt.Sprintf("\n%s\n{\n", signature)
	if readType.Typ() != "ByteArray" && typ.Typ() != "ByteArray" {
		if busWidth == st.Width {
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
}
