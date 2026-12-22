package vhdlapb

import (
	"fmt"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
)

func genStatic(st *fn.Static, fmts *BlockEntityFormatters) {
	acs := st.Access
	if acs.Type != "SingleOneReg" {
		panic("unimplemented")
	}

	value := initLiteral(st.InitValue, st.Width)
	fmts.EntityFunctionalPorts += fmt.Sprintf(
		";\n  %s_o : out std_logic_vector(%d downto 0) := %s",
		st.Name, st.Width-1, value,
	)

	code := fmt.Sprintf(
		"    apb_com.rdata(%d downto %d) <= %s; -- %s\n",
		acs.EndBit, acs.StartBit, value, st.Name,
	)
	fmts.RegistersAccess.add(acs.AddrRange(), code)
}
