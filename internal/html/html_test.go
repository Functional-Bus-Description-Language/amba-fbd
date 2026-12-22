package html

import (
	"bytes"
	"os"
	"path/filepath"
	"testing"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/types"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/viz"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/args"
)

func TestGenerate(t *testing.T) {
	old := args.Html
	t.Cleanup(func() { args.Html = old })
	args.Html.Path = filepath.Join(t.TempDir(), "docs")
	args.Html.RegName = "registers.html"

	bus := &fn.Block{
		Func:  fn.Func{Name: "main", Count: 1},
		Width: 32,
		Sizes: types.Sizes{Own: 1, Aligned: 1},
	}
	var want bytes.Buffer
	if err := viz.WriteHTML(&want, bus.ToJSON()); err != nil {
		t.Fatal(err)
	}

	if err := Generate(bus); err != nil {
		t.Fatal(err)
	}
	got, err := os.ReadFile(filepath.Join(args.Html.Path, args.Html.RegName))
	if err != nil {
		t.Fatal(err)
	}
	if !bytes.Equal(got, want.Bytes()) {
		t.Error("generated register map differs from viz.WriteHTML output")
	}
}
