package csync

import (
	"fmt"
	"strings"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/c"
)

func genProc(p *fn.Proc, hFmts *BlockHFormatters, cFmts *BlockCFormatters) {
	sig := genProcSignature(p, hFmts)

	hFmts.Code += "\n" + sig + ";\n"

	cFmts.Code += fmt.Sprintf("\n%s\n{\n", sig)
	if len(p.Params) == 0 && len(p.Returns) == 0 {
		callAddr := cFmts.addr(*p.CallAddr)
		cFmts.Code += fmt.Sprintf("\treturn iface->write(iface, %s, 0);\n", callAddr)
	}

	if len(p.Params) > 0 {
		genProcParamsAccess(p, cFmts)
	}

	if len(p.Returns) > 0 {
		genProcReturnsAccess(p, cFmts)
	}

	cFmts.Code += "};\n"
}

func genProcSignature(p *fn.Proc, hFmts *BlockHFormatters) string {
	prefix := "int amba_fbd_" + hFmts.BlockName + "_" + p.Name

	params := strings.Builder{}
	params.WriteString("amba_fbd_iface_t * const iface")

	for _, p := range p.Params {
		params.WriteString(
			", const " + c.WidthToWriteType(p.Width).String() + " " + p.Name,
		)
	}

	for _, r := range p.Returns {
		params.WriteString(
			", " + c.WidthToReadType(r.Width).String() + " const " + r.Name,
		)
	}

	return prefix + "(" + params.String() + ")"
}

func genProcParamsAccess(p *fn.Proc, cFmts *BlockCFormatters) {
	if p.ParamsBufSize() == 1 {
		genProcParamsAccessSingleWrite(p, cFmts)
	} else {
		genProcParamsAccessBlockWrite(p, cFmts)
	}
}

func genProcParamsAccessSingleWrite(p *fn.Proc, cFmts *BlockCFormatters) {
	if p.Delay == nil && len(p.Returns) == 0 {
		genProcParamsAccessSingleWriteNoDelayNoReturns(p, cFmts)
	} else {
		panic("unimplemented")
	}
}

func genProcParamsAccessSingleWriteNoDelayNoReturns(p *fn.Proc, cFmts *BlockCFormatters) {
	callAddr := cFmts.addr(*p.CallAddr)

	cFmts.Code += fmt.Sprintf("\treturn iface->write(iface, %s, ", callAddr)
	for i, param := range p.Params {
		if i != 0 {
			cFmts.Code += " | "
		}
		cFmts.Code += singleRegWriteExpr(param.Name, param.Access)
	}
	cFmts.Code += ");\n"
}

func genProcParamsAccessBlockWrite(p *fn.Proc, cFmts *BlockCFormatters) {
	if p.Delay == nil && len(p.Returns) == 0 {
		genProcParamsAccessBlockWriteNoDelayNoReturns(p, cFmts)
	} else {
		panic("unimplemented")
	}
}

func genProcParamsAccessBlockWriteNoDelayNoReturns(proc *fn.Proc, cFmts *BlockCFormatters) {
	cFmts.Code += fmt.Sprintf("\t%s buf[%d] = {0};\n\n", c.WidthToWriteType(busWidth), proc.ParamsBufSize())

	for _, param := range proc.Params {
		idx := param.Access.StartAddr - proc.ParamsStartAddr()
		cFmts.Code += fmt.Sprintf("\tbuf[%d] |= %s;\n", idx, singleRegWriteExpr(param.Name, param.Access))
	}

	cFmts.Code += fmt.Sprintf(
		"\n\treturn iface->writeb(iface, %s, buf, %d);\n",
		cFmts.addr(proc.ParamsStartAddr()), proc.ParamsBufSize(),
	)
}

func genProcReturnsAccess(p *fn.Proc, cFmts *BlockCFormatters) {
	// An explicit zero delay still requires a call write before reading the results.
	if p.IsReturn() && p.Delay != nil && p.Delay.S == 0 && p.Delay.Ns == 0 {
		errName := "call_err"
		for p.HasFunctionality(errName) {
			errName += "_"
		}
		cFmts.Code += fmt.Sprintf(`	const int %s = iface->write(iface, %s, 0);
	if (%[1]s)
		return %[1]s;
`, errName, cFmts.addr(*p.CallAddr))
	}

	if p.ReturnsBufSize() == 1 {
		genProcReturnsAccessSingleRead(p, cFmts)
	} else {
		genProcReturnsAccessBlockRead(p, cFmts)
	}
}

func genProcReturnsAccessSingleRead(proc *fn.Proc, cFmts *BlockCFormatters) {
	cFmts.Code += fmt.Sprintf("\t%s _rdata;\n", c.WidthToWriteType(busWidth))

	exitAddr := cFmts.addr(*proc.ExitAddr)

	cFmts.Code += fmt.Sprintf("\tconst int err = iface->read(iface, %s, &_rdata);\n", exitAddr)
	cFmts.Code += "\tif (err)\n\t\t return err;\n"

	for _, r := range proc.Returns {
		switch acs := r.Access; acs.Type {
		case "SingleOneReg":
			cFmts.Code += fmt.Sprintf(
				"\t*%s = (_rdata >> %d) & 0x%X;\n",
				r.Name, acs.StartBit, c.MaskToValue(acs.StartBit, acs.EndBit),
			)
		default:
			panic("unimplemented")
		}
	}
	cFmts.Code += "\treturn 0;\n"
}

func genProcReturnsAccessBlockRead(proc *fn.Proc, cFmts *BlockCFormatters) {
	startAddr := proc.ReturnsStartAddr()

	// Rename local variable in case of conflict with return names
	bufName, countName := "buf", "n"
	for proc.HasFunctionality(bufName) || proc.HasFunctionality(countName) {
		bufName += "_"
		countName += "_"
	}

	bufSize := proc.ReturnsBufSize()
	cFmts.Code += fmt.Sprintf("\t%s %s[%d];\n", c.WidthToWriteType(busWidth), bufName, bufSize)
	cFmts.Code += fmt.Sprintf(
		"\tconst int %s = iface->readb(iface, %s, %s, %d);\n",
		countName, cFmts.addr(startAddr), bufName, bufSize,
	)
	cFmts.Code += fmt.Sprintf(`	if (%[1]s < 0)
		return %[1]s;
	if (%[1]s != %[2]d)
		return -1;
`, countName, bufSize)

	for _, r := range proc.Returns {
		switch acs := r.Access; acs.Type {
		case "SingleOneReg":
			cFmts.Code += fmt.Sprintf(
				"\t*%s = (%s[%d] >> %d) & 0x%X;\n",
				r.Name, bufName, acs.StartAddr-startAddr, acs.StartBit, c.MaskToValue(acs.StartBit, acs.EndBit),
			)
		default:
			panic("unimplemented")
		}
	}
	cFmts.Code += "\treturn 0;\n"
}
