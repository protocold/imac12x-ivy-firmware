# UEFIPayload patch

`imac12x-edk2-uefipayload-imac12-generic.patch` contains the project-specific
UEFIPayload changes used by the released coreboot images.

Base:

`1d840d4e6ed0e9a13fee47936c330f4f0cbf6510` in
`https://github.com/mrchromebox/edk2`

Project branch head:

`eeaa74c8ae6535502efae9f99d5d2af3efe96cf6` (`imac12-generic`)

The most important production fix is the USB-settle loop before boot-option
creation. It prevents bootable USB devices behind chained hubs from being
missed when enumeration finishes after the first EDK2 `ConnectAll` pass. The
final generic payload carries no MXM-card-specific embedded content.

See [`../coreboot-patches/README.md`](../coreboot-patches/README.md) for the
combined coreboot/payload rebuild outline and exact binary provenance.
