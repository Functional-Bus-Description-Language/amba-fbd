package html

import (
	"errors"
	"os"
	"path/filepath"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/viz"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/args"
)

func Generate(bus *fn.Block) error {
	if err := os.MkdirAll(args.Html.Path, 0o775); err != nil {
		return err
	}
	f, err := os.Create(filepath.Join(args.Html.Path, args.Html.RegName))
	if err != nil {
		return err
	}
	err = viz.WriteHTML(f, bus.ToJSON())
	return errors.Join(err, f.Close())
}
