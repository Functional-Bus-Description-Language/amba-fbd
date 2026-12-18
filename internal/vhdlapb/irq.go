package vhdlapb

import (
	"fmt"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/types"
)

type edgeIRQ struct {
	*fn.Irq
	SignalType string
	Zero       string // Reset value for pulse, '0' for std_logic and (others => '0') for vector.
}

func genEdgeIRQ(irq *fn.Irq, fmts *BlockEntityFormatters) {
	signalType := "std_logic"
	valueFmt := "'%s'"
	if irq.IsArray {
		signalType = fmt.Sprintf("std_logic_vector(%d downto 0)", irq.Count-1)
		valueFmt = "(others => '%s')"
	}

	fmts.EntityFunctionalPorts += fmt.Sprintf(`;
  %s_i : in  %s;
  %[1]s_o : out %[2]s`, irq.Name, signalType)
	fmts.EdgeIRQs = append(fmts.EdgeIRQs, edgeIRQ{irq, signalType, fmt.Sprintf(valueFmt, "0")})

	if !irq.AddEnable {
		return
	}

	init := ""
	if irq.EnableInitValue != "" {
		init = " := " + fmt.Sprintf(valueFmt, irq.EnableInitValue.ValueLiteral())
	}
	fmts.SignalDeclarations += fmt.Sprintf("signal %s_enable : %s%s;\n", irq.Name, signalType, init)
	if irq.EnableResetValue != "" {
		fmts.IRQEnableReset += fmt.Sprintf("\n  %s_enable <= %s;",
			irq.Name, fmt.Sprintf(valueFmt, irq.EnableResetValue.ValueLiteral()))
	}
	genIRQEnableAccess(irq, fmts)
}

func genIRQEnableAccess(irq *fn.Irq, fmts *BlockEntityFormatters) {
	// Enable bits are packed consecutively, one per IRQ input.
	acs := irq.EnableAccess
	offset := int64(0)
	for addr := acs.StartAddr; addr <= acs.EndAddr; addr++ {
		lo, hi := int64(0), acs.RegWidth-1
		if addr == acs.StartAddr {
			lo = acs.StartBit
		}
		if addr == acs.EndAddr {
			hi = acs.EndBit
		}

		enable := irq.Name + "_enable"
		bits := fmt.Sprintf("(%d)", lo)
		if irq.IsArray {
			enable += fmt.Sprintf("(%d downto %d)", offset+hi-lo, offset)
			bits = fmt.Sprintf("(%d downto %d)", hi, lo)
		}
		code := fmt.Sprintf(`
    if apb_req.write = '1' and apb_req.enable = '1' then
      %s <= apb_req.wdata%s;
    end if;
    apb_com.rdata%[2]s <= %[1]s;`, enable, bits)
		fmts.RegistersAccess.add(types.SingleRange{Start: addr, End: addr}, code)
		offset += hi - lo + 1
	}
}
