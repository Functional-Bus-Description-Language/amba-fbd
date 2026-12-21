package utils

import (
	"slices"

	"github.com/Functional-Bus-Description-Language/go-fbdl/pkg/fbdl/fn"
)

// Block is a wrapper for fn.Block. It is needed, because in some languages
// or implementations the hierarchy must be flattened. In such case, there
// is a need to resolve name conflicts.
type Block struct {
	Name      string
	NameLevel int
	Path      []string
	Block     *fn.Block
	StartAddr int64 // Global register address of the first instance along this path.
}

// Rename renames Block based on the NameLevel and Path.
// NameLevel indicates how many Path elements should be included in the Name.
// NameLevel field is incremented internally. Path elements are taken from the end.
func (b *Block) Rename() {
	if b.NameLevel < len(b.Path) {
		b.NameLevel += 1
	}

	name := b.Path[len(b.Path)-1]
	for i := 1; i < b.NameLevel; i++ {
		name = b.Path[len(b.Path)-i-1] + "_" + name
	}

	b.Name = name
}

func CollectBlocks(bus *fn.Block) []Block {
	var blocks []Block
	var collect func(*fn.Block, []string, int64)
	collect = func(blk *fn.Block, path []string, parentAddr int64) {
		path = slices.Concat(path, []string{blk.Name})
		startAddr := blk.InstanceBaseAddr(parentAddr, 0)
		blocks = append(blocks, Block{
			Name: blk.Name, NameLevel: 1, Path: path, Block: blk, StartAddr: startAddr,
		})

		for _, sb := range blk.Subblocks {
			collect(sb, path, startAddr)
		}
	}
	collect(bus, nil, 0)
	return blocks
}

func ResolveBlockNameConflicts(blocks []Block) {
	for i := range blocks[:len(blocks)-1] {
		conflicts := []*Block{&blocks[i]}
		for j := range blocks[i+1:] {
			if blocks[i].Name == blocks[i+j+1].Name {
				conflicts = append(conflicts, &blocks[i+j+1])
			}
		}
		if len(conflicts) == 1 {
			continue
		}

		for {
			for _, be := range conflicts {
				be.Rename()
			}

			foundConflict := false
			newNames := map[string]bool{}
			for _, be := range conflicts {
				if _, exist := newNames[be.Name]; exist {
					foundConflict = true
					break
				} else {
					newNames[be.Name] = true
				}
			}

			if !foundConflict {
				break
			}
		}

		ResolveBlockNameConflicts(blocks)
	}
}
