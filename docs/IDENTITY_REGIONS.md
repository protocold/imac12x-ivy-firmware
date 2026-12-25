# Identity regions and image types

The release uses two different image types:

- **coreboot `.fullchip.bin` images** — complete full-chip images with no Apple
  machine identity. They can be flashed as-is when the exact logic-board model
  matches.
- **Apple EFI `.sanitized.bin` templates** — images whose machine-specific
  regions were erased to `0xff`. They are not flashable until personalized with
  a full-chip backup from the exact target machine.

All offsets below are byte offsets in the 8 MiB flash image. End offsets are
exclusive.

## Apple EFI templates

| Range | Size | Contents |
|---|---:|---|
| `0x6d8000-0x700000` | 160 KiB | Complete Apple NVRAM firmware volume, including runtime variable stores and Apple `Fsys`/`Gaid` identity stores |
| `0x7e0000-0x800000` | 128 KiB | Both per-machine boot-block firmware volumes at the top of flash, including factory/identity data |

Erasing complete regions is intentionally conservative: it removes not only
serial-like identity fields, but also runtime NVRAM contents, network or boot
state, factory identity blocks, and other per-machine material that is unsafe
or inappropriate to publish.

The personalization script copies these same two complete ranges from the
user-supplied source image.

The Intel flash descriptor and ME region are not copied for Apple templates.
The Apple line deliberately replaces stock ME7 with a shared, cleaned
iMac2011-generation ME 8 component. That means the source machine's original
ME data/EFFS is not migrated into the personalized output. This is part of the
firmware design, not an omission in the sanitizer.

## coreboot full-chip images

The coreboot images are not sanitized templates. They are complete 8 MiB flash
images consisting of:

- the Intel flash descriptor and a board-appropriate Intel ME 7.0.1193.0 low
  region
- blank padding where the descriptor leaves the low BIOS area unused
- the board-specific coreboot payload in the upper flash area

Their flash descriptors mark the Intel GbE and platform-data regions unused.
They do not contain the Apple serial/NVRAM/`Fsys`/`Gaid` or per-machine Apple
boot-block identity data that the Apple EFI templates must carry. They therefore
do not need personalization: use the 820-2828 image only on 820-2828 and the
820-3126 image only on 820-3126.

The two coreboot images use healthy ME7 builds appropriate to their boards.
This is intentional and different from the Apple EFI lineage's cleaned ME8
component. The ME 8.1 coreboot experiment was root-caused as the macOS S3
regression and must not be transplanted into the released coreboot images.

## Safety consequences

- Apple EFI templates are not expected to boot before personalization because
  they lack their NVRAM/identity volume and top boot-block volumes.
- coreboot full-chip images are expected to be complete, but only for the exact
  matching board model.
- A personalized Apple image contains machine-specific data again and must not
  be shared.

Regardless of image type, keep an external-SPI recovery path and a verified
backup available before flashing.
