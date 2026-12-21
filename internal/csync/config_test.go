package csync

import (
	"strings"
	"testing"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/types"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/c"
)

func TestConfigWriteMask(t *testing.T) {
	oldWidth, oldType := busWidth, readType
	defer func() { busWidth, readType = oldWidth, oldType }()
	busWidth = 32
	readType = c.WidthToReadType(busWidth)

	// A seven-bit configuration must discard bit 7 before moving into bits 3 through 9.
	cfg := &fn.Config{
		Func:  fn.Func{Name: "cfg"},
		Width: 7,
		Access: types.Access{
			Type: "SingleOneReg", RegWidth: busWidth, StartBit: 3, EndBit: 9,
		},
	}
	src := BlockCFormatters{}
	genConfig(cfg, &BlockHFormatters{}, &src)
	if want := "((uint32_t)data & 0x7f) << 3"; !strings.Contains(src.Code, want) {
		t.Errorf("config write: expected %q in %s", want, src.Code)
	}
}
