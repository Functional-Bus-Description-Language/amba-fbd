package csync

import (
	"strings"
	"testing"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/types"
)

func TestProcParamShift(t *testing.T) {
	oldWidth := busWidth
	defer func() { busWidth = oldWidth }()

	for _, tt := range []struct {
		width int64
		want  string
	}{
		{32, "(uint32_t)high << 16"},
		{64, "(uint64_t)high << 32"},
	} {
		busWidth = tt.width
		param := func(name string, addr, bit int64) *fn.Param {
			return &fn.Param{
				Func:  fn.Func{Name: name},
				Width: tt.width / 2,
				Access: types.Access{
					Type: "SingleOneReg", RegWidth: tt.width,
					StartAddr: addr, EndAddr: addr, StartBit: bit,
				},
			}
		}

		// The upper half must be widened before shifting into the register's top bit.
		addr := int64(1)
		p := &fn.Proc{
			CallAddr: &addr,
			Params:   []*fn.Param{param("low", 1, 0), param("high", 1, tt.width/2)},
		}
		src := BlockCFormatters{}
		genProcParamsAccess(p, &src)
		if !strings.Contains(src.Code, tt.want) {
			t.Errorf("single write: expected %q in %s", tt.want, src.Code)
		}

		// Adding an earlier word must preserve the same widening in the block write.
		p.Params = append([]*fn.Param{param("first", 0, 0)}, p.Params...)
		src = BlockCFormatters{}
		genProcParamsAccess(p, &src)
		if !strings.Contains(src.Code, tt.want) {
			t.Errorf("block write: expected %q in %s", tt.want, src.Code)
		}
	}
}
