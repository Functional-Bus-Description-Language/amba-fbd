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
		width, fieldWidth int64
		want              string
	}{
		{32, 7, "((uint32_t)low & 0x7f) << 0"},
		{32, 16, "((uint32_t)high & 0xffff) << 16"},
		{64, 32, "((uint64_t)high & 0xffffffff) << 32"},
	} {
		busWidth = tt.width
		param := func(name string, addr, bit int64) *fn.Param {
			return &fn.Param{
				Func:  fn.Func{Name: name},
				Width: tt.fieldWidth,
				Access: types.Access{
					Type: "SingleOneReg", RegWidth: tt.width,
					StartAddr: addr, EndAddr: addr,
					StartBit: bit, EndBit: bit + tt.fieldWidth - 1,
				},
			}
		}

		// Each argument must stay in its own field, including at the register's top bit.
		addr := int64(1)
		p := &fn.Proc{
			CallAddr: &addr,
			Params:   []*fn.Param{param("low", 1, 0), param("high", 1, tt.fieldWidth)},
		}
		src := BlockCFormatters{}
		genProcParamsAccess(p, &src)
		if !strings.Contains(src.Code, tt.want) {
			t.Errorf("single write: expected %q in %s", tt.want, src.Code)
		}

		// Adding an earlier word must preserve the same packing in the block write.
		p.Params = append([]*fn.Param{param("first", 0, 0)}, p.Params...)
		src = BlockCFormatters{}
		genProcParamsAccess(p, &src)
		if !strings.Contains(src.Code, tt.want) {
			t.Errorf("block write: expected %q in %s", tt.want, src.Code)
		}
	}
}

func TestReturnProcZeroDelay(t *testing.T) {
	oldWidth := busWidth
	defer func() { busWidth = oldWidth }()
	busWidth = 32

	result := func(name string, addr int64) *fn.Return {
		return &fn.Return{
			Func:  fn.Func{Name: name},
			Width: 32,
			Access: types.Access{
				Type: "SingleOneReg", RegWidth: 32, EndBit: 31,
				StartAddr: addr, EndAddr: addr,
			},
		}
	}
	proc := &fn.Proc{Func: fn.Func{Name: "measure"}, Returns: []*fn.Return{result("value", 3)}}
	generate := func() string {
		src := BlockCFormatters{BlockName: "main"}
		genProc(proc, &BlockHFormatters{BlockName: "main"}, &src)
		return src.Code
	}

	// Without a delay the read itself invokes the procedure.
	proc.ExitAddr = new(int64(3))
	if code := generate(); strings.Contains(code, "iface->write") || !strings.Contains(code, "iface->read(") {
		t.Errorf("expected a read only, got %s", code)
	}

	// Explicit zero delay requires a successful call write before the result read.
	proc.Delay = &types.Time{}
	proc.CallAddr = new(int64(3))
	const call = "iface->write(iface, AMBA_FBD_main_START_ADDR + 3, 0)"
	checkCall := func(read string) {
		t.Helper()
		code := generate()
		before, _, found := strings.Cut(code, read)
		if !found || !strings.Contains(before, call) || strings.Count(code, "iface->write") != 1 {
			t.Errorf("expected one call before %s, got %s", read, code)
		}
	}
	checkCall("iface->read(")

	// The block call still targets the first register even though the last read signals exit.
	proc.Returns = append(proc.Returns, result("call_err", 4))
	proc.ExitAddr = new(int64(4))
	checkCall("iface->readb(")
}
