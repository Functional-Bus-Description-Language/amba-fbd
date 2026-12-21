package vhdlapb

import (
	"cmp"
	"fmt"
	"slices"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/types"
)

type RegisterMap map[types.SingleRange]string

// add keeps the address ranges disjoint. A field can share some or all of
// the registers in an array, even if other fields already split that array.
func (regMap RegisterMap) add(addrRng types.SingleRange, code string) {
	if addrRng.End < addrRng.Start {
		panic(fmt.Sprintf("addrRng.End (%d) < addrRng.Start (%d)", addrRng.End, addrRng.Start))
	}

	var overlaps []types.SingleRange
	for r := range regMap {
		if r.Overlaps(addrRng) {
			overlaps = append(overlaps, r)
		}
	}
	slices.SortFunc(overlaps, func(a, b types.SingleRange) int {
		return cmp.Compare(a.Start, b.Start)
	})

	for _, r := range overlaps {
		old := regMap[r]
		delete(regMap, r)

		// Preserve the prefix belonging to only one of the two ranges.
		if r.Start < addrRng.Start {
			regMap[types.SingleRange{Start: r.Start, End: addrRng.Start - 1}] = old
		} else if addrRng.Start < r.Start {
			regMap[types.SingleRange{Start: addrRng.Start, End: r.Start - 1}] = code
		}

		shared := types.SingleRange{Start: max(r.Start, addrRng.Start), End: min(r.End, addrRng.End)}
		regMap[shared] = old + code
		if r.End > addrRng.End {
			regMap[types.SingleRange{Start: addrRng.End + 1, End: r.End}] = old
		}
		if r.End >= addrRng.End {
			return
		}
		addrRng.Start = r.End + 1
	}
	regMap[addrRng] = code
}
