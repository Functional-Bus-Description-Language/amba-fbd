package vhdlapb

import (
	"log"
	"os"
	"sync"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/pkg"
	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/types"

	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/args"
	"github.com/Functional-Bus-Description-Language/amba-fbd/internal/utils"
)

var busWidth int64

func initLiteral(value types.BitStr, width int64) types.BitStr {
	// go-fbdl's Extend cannot pad octal literals directly.
	if value.IsOctal() && value.BitWidth() < width {
		value = value.ToBin()
	}
	return value.Extend(width)
}

func Generate(bus *fn.Block, pkgsConsts map[string]*pkg.Package) {
	busWidth = bus.Width

	err := os.MkdirAll(args.VhdlApb.Path, os.FileMode(int(0775)))
	if err != nil {
		log.Fatalf("generate vhdl-apb: %v", err)
	}

	blocks := utils.CollectBlocks(bus)
	utils.ResolveBlockNameConflicts(blocks)

	var wg sync.WaitGroup
	defer wg.Wait()

	genAPBPackage(pkgsConsts)

	for _, b := range blocks {
		wg.Add(1)
		go genBlock(b, &wg)
	}
}
