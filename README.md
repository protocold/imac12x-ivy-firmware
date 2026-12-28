# iMac12,x firmware: Ivy Bridge and AMD-GCN sleep work

Experimental firmware for selected 2011 iMac logic boards, developed through
two independent lineages:

- a native **coreboot** port for Apple boards **820-2828** (27-inch iMac12,2)
  and **820-3126** (21.5-inch iMac12,1)
- patched **Apple EFI** images for **820-2828**, using either an ASUS-derived
  Ivy memory-reference-code module or Apple's own 2012 iMac memory-init module

The project began as Ivy Bridge CPU enablement, but that is not its only use.
The AMD-GCN sleep/wake work is independently useful on machines still running
their original Sandy Bridge CPUs.

This release is the result of many sleepless nights and more than 500 flashes
across the two firmware lineages — no kidding. It is bench-proven research
firmware, not an Apple, Intel, ASUS, or coreboot product. External
SPI-programmer recovery is mandatory.

## Not just for Ivy upgrades

If you are keeping the original Sandy Bridge CPU but have installed an AMD
GCN1-3 MXM card, the wake-reset work here is still relevant to you. You do not
need to care about the Ivy memory-init problem to benefit from the sleep fix.

For Apple EFI on 820-2828, **`r29A` is the conservative Sandy + AMD-GCN
starting point**: on Sandy it keeps Apple's original 2011 memory-init path,
while retaining the r28-line AMD wake-reset and Thunderbolt-rail handling.
`r28` is the corresponding ASUS-MRC variant. For coreboot, Sandy is also part
of the validation story rather than a legacy afterthought — the real 820-3126
validation machine runs its installed Sandy i7-2600S, and the same card-aware
GPU recovery work applies regardless of whether the goal is Sandy sleep or an
Ivy upgrade.

In short: Ivy enablement is one major part of this release, not the only
reason to use it.

## TL;DR

There are six 8 MiB firmware images in [`firmware/`](firmware/):

- **Two coreboot full-chip images.** These contain no Apple machine identity
  and can be flashed as-is when the exact logic-board model matches.
- **Four Apple EFI templates.** These are deliberately **not** flashable as
  downloaded because their machine-specific NVRAM/identity and boot-block
  regions have been erased.

For coreboot, choose only the image for the exact board model. Do not
cross-flash 820-2828 and 820-3126.

For Apple EFI, personalize one template with a full-chip backup from the exact
target machine before flashing:

```sh
python3 tools/personalize_firmware.py \
  firmware/apple-efi-imac12_2-r28-asus4102-amd-gcn-goponly.sanitized.bin \
  my-stock-or-backup-fullchip.bin \
  personalized.bin
```

The personalized Apple output then contains your machine's private identity
data. Do not share it.

Recommended starting points:

- **820-2828, open/maintainable firmware:** use the 820-2828 coreboot
  resume-fix ME7 full-chip image. The diagnostics-off firmware payload was
  externally full-chip flashed and validated on the Ivy i5-3450 bench board in
  a cardless configuration: two Linux cold boots in 56/57 seconds and 4/4
  Linux S3 resumes with no extra GPU reset.
- **820-3126:** use the 820-3126 coreboot resume-fix ME7 full-chip image. The
  instrumented validation build was written to the real machine as a complete
  8 MiB chip image, verified, read back, cold-booted after AC removal, and
  passed 6/6 Linux S3 cycles. The same validation coreboot region had also
  passed 6/6 macOS unattended wake tests. The shipped image is the production
  diagnostics-off counterpart of that validated line; a confirmation flash of
  the stripped configuration is still pending. No Ivy CPU has been physically
  tested in that machine, but Ivy is expected to work because the 820-3126
  port shares the same coreboot codebase and native memory-init path as the
  proven 820-2828 port, with board-specific variant handling. Treat that as
  informed expectation, not proof, until someone tests it.
- **820-2828, closest-to-stock Apple behavior:** first choose a memory-init
  branch (Apple 2012 or ASUS 4102), then choose the GPU/wake variant. Use
  `r28` or `r29A` for AMD GCN1-3 MXM cards (sleep fix) that need wake-reset and
  Thunderbolt-rail handling; use `r27` or `r29N` for NVIDIA MXM cards or
  machines whose GPU survives stock sleep/wake.
- **820-3126 Apple EFI experiment:** the Apple-side patch architecture is
  expected to be portable to a user's own 820-3126 firmware dump, but it has
  not been tested beyond coreboot. No validated 820-3126 Apple image or
  one-click patcher is included yet; treat any such experiment as unproven and
  report the result.

Read [the journey](docs/JOURNEY.md) for the human-scale story of how this
project got here.

## Support my work

If this release saves you time or helps with your own firmware experiments,
consider buying me a coffee. Contributions help fund the programmers, debug
adapters, donor hardware, replacement boards, GPUs, and other tools used for
this kind of long-running hardware work.

**[☕ Buy me a coffee via PayPal](https://www.paypal.com/cgi-bin/webscr?cmd=_donations&business=hotdealforever%40gmail.com&item_name=Support+iMac12x+Ivy+Firmware&currency_code=USD)**

You can also send support directly to my PayPal email:
`hotdealforever@gmail.com`. Contributions are entirely optional.

## Included firmware images

| Image | Board | Lineage | Intended use / status |
|---|---|---|---|
| [`coreboot-imac12_2-820-2828-resumefix-me7-2026-12-26.fullchip.bin`](firmware/coreboot-imac12_2-820-2828-resumefix-me7-2026-12-26.fullchip.bin) | 820-2828 | coreboot 26.09 production port | **Resume-fix ME7 image, diagnostics off.** The diagnostics-off firmware payload was externally full-chip flash-validated on the Ivy i5-3450 bench board, cardless/Linux-focused: two cold boots to DietPi in 56/57 seconds and 4/4 Linux S3 resumes with no extra GPU reset. Windows untested; macOS not validated on this image. |
| [`coreboot-imac12_1-820-3126-resumefix-me7-2026-12-26.fullchip.bin`](firmware/coreboot-imac12_1-820-3126-resumefix-me7-2026-12-26.fullchip.bin) | 820-3126 | coreboot 26.09 production port | **Resume-fix ME7 image, diagnostics off.** The instrumented validation build was whole-chip written, verified, read back, AC-cold-booted, and passed 6/6 Linux S3 cycles on the real 820-3126 with its installed Sandy i7-2600S; the same validation coreboot region had already passed 6/6 macOS unattended wake tests. The stripped production configuration still awaits a confirmation flash. No Ivy CPU test on this board, though Ivy is expected but unproven because the two boards share the same coreboot codebase and native memory-init path. Windows untested. |
| [`apple-efi-imac12_2-r27-asus4102-nvidia-goponly.sanitized.bin`](firmware/apple-efi-imac12_2-r27-asus4102-nvidia-goponly.sanitized.bin) | 820-2828 | Apple EFI + ASUS 4102 MRC | **NVIDIA / no-wake-reset variant.** Intended for NVIDIA MXM cards or other GPUs that survive stock sleep/wake. Requires personalization. |
| [`apple-efi-imac12_2-r28-asus4102-amd-gcn-goponly.sanitized.bin`](firmware/apple-efi-imac12_2-r28-asus4102-amd-gcn-goponly.sanitized.bin) | 820-2828 | Apple EFI + ASUS 4102 MRC | **AMD-GCN / wake-reset variant.** Intended for AMD GCN1-3 MXM cards that need the once-per-wake platform reset and Thunderbolt-rail handling. Requires personalization. |
| [`apple-efi-imac12_2-r29a-apple2012-amd-gcn-goponly.sanitized.bin`](firmware/apple-efi-imac12_2-r29a-apple2012-amd-gcn-goponly.sanitized.bin) | 820-2828 | Apple EFI + Apple 2012 MemoryInit | **AMD-GCN / wake-reset variant.** Apple 2012 memory init on the r28-style wake-reset/Thunderbolt-rail base. Requires personalization. |
| [`apple-efi-imac12_2-r29n-apple2012-nvidia-goponly.sanitized.bin`](firmware/apple-efi-imac12_2-r29n-apple2012-nvidia-goponly.sanitized.bin) | 820-2828 | Apple EFI + Apple 2012 MemoryInit | **NVIDIA / no-wake-reset variant.** Apple 2012 memory init on the r27-style simpler wake base. Requires personalization. |

`GOPonly` is the filename lineage used for these final Apple images. They
already include `EnableGop` for UEFI/GOP video output.

The Apple EFI images also integrate patch work derived from
[m0bil's public iMac UEFI patches](https://github.com/m0bil/imac-uefi-patches),
including the iGPU-disable platform-policy patch, the SPI flash-protection
bypass/unlock, the 64-bit PCIe address-space window used by Windows UEFI
resource allocation (including the well-known Windows audio fix), and the
turbo-overclocking/maxbins unlock. The flash unlock intentionally weakens
firmware write protection; understand that tradeoff before using software
flashing.

## Critical compatibility warnings

- **Do not cross-flash board variants.** 820-2828 and 820-3126 images are not
  interchangeable. If you deliberately experiment with cross-board adaptation
  anyway, you do so entirely at your own risk; please report any new findings.
- **The Apple EFI templates are for 820-2828 only.** The 820-3126 Apple path
  is expected to work when the same patch architecture is adapted to a
  user's own 820-3126 firmware dump, but it has not been tested beyond
  coreboot. No validated 820-3126 Apple image or one-click patcher is included
  in this release.
- **coreboot images are complete full-chip images.** They can be flashed as-is
  when the exact board model matches; they do not contain or need Apple serial,
  NVRAM, or boot-block identity data.
- **Apple EFI templates are not complete as downloaded.** They must be
  personalized from a full-chip backup of the exact target machine.
- All release images are full-chip images. Do not flash a bare coreboot build
  artifact or a partial update/capsule file.
- Use an external SPI programmer and keep a verified backup. In-circuit
  flashing can fail if the board's power/standby state or SPI bus ownership is
  wrong.
- Production `0x306A9` Ivy Bridge CPUs are the intended CPU class. The main
  local validation CPU was an i5-3450. An i7-3770K is architecturally within
  the admitted class but was not independently hardware-proven in the final
  images.
- **Windows on coreboot has not been tested on either board.** It may work,
  but no validation exists yet; testers and reports are needed.
- Local final Apple EFI validation was Linux-focused. macOS and Windows
  behavior on the final Apple memory-training branches is not broadly proven.
- If booting macOS on coreboot is the intention, OpenCore must be part of the
  boot chain on top of coreboot. coreboot/EDK2 by itself is not a macOS boot
  environment. Linux does not require OpenCore.
- The Apple images use a cleaned iMac2011-generation ME 8 firmware component as
  a deliberate compromise. Linux-visible MEI behavior is abnormal/recovery-like;
  do not interpret this as a healthy stock-like ME installation. Personalizing an
  Apple template does **not** migrate or preserve the source machine's original
  ME7/ME data or EFFS; the shared cleaned ME component is intentional.
- The coreboot images are different: they intentionally use healthy
  board-appropriate Intel ME 7.0.1193.0 regions. The cleaned ME 8.1 experiment
  was root-caused as the macOS S3 regression on coreboot because it ran in
  Recovery/Image Failure; do not “upgrade” the coreboot images to that ME 8.1
  component.
- A rare pre-boot power-cycle wedge was observed across all three memory-init
  families and was never fully root-caused. It appeared to be platform/hardware
  marginality rather than a regression in one final variant.
- These are experimental, hardware-dependent images. Exact behavior can vary
  with CPU stepping, DIMM vendor/rank/organization, MXM GPU, OS, boot chain,
  and board condition.

## Feedback and test reports

This release is meant to be tested carefully, with external-SPI recovery in
place. Both successful and unsuccessful reports are useful. When possible,
include the board number, image filename, CPU, DIMM vendor/model/rank/amount,
MXM GPU, OS and boot chain, plus cold-boot, warm-reboot, and sleep/resume
results.

The 820-3126 Apple-side path is especially experimental. It is expected to be
portable to a user's own 820-3126 dump using the same patch architecture, but
it has not been tested beyond coreboot and no validated image or one-click
patcher is included yet. I plan to test it later; careful independent
experiments and feedback are welcome.

Do not attach personalized firmware images, serial numbers, or other private
machine identity data to public reports.

## Integrated GPU policy

Both firmware families disable the Intel iGPU; that is intentional.

- The Apple EFI templates use the m0bil-derived platform-policy patch to
  disable the iGPU. This was part of the original Ivy cold-boot breakthrough:
  it avoided an incompatible integrated-graphics/stolen-memory policy path so
  the discrete GPU could own the display.
- The coreboot images set `device ref igd off` in the mainboard devicetree,
  matching the Apple firmware's discrete-GPU-only policy and hiding the iGPU HDMI
  codec from the PCH HDA link.

These machines route the internal panel through the discrete graphics/PEG path.
Do not expect the Intel iGPU alone to drive the internal panel.

## Using the coreboot images

The two `.fullchip.bin` coreboot images are ready-made 8 MiB flash images for
their respective board models. They do not require
`tools/personalize_firmware.py` because they do not carry per-machine Apple
identity data.

Use them only on the exact board model named in the filename:

- `820-2828` for the 27-inch iMac12,2 board
- `820-3126` for the 21.5-inch iMac12,1 board

Both images are ME7 resume-fix builds with USB debug and the former S3/boot
diagnostic instrumentation compiled out. They retain the functional hardware
workarounds: RTC-well CMOS scrub, GPU strap self-heal, Light Ridge Thunderbolt
power-on, Apple-compatible sleep preparation, DRAM-reset-gate handling,
wake-status preservation, and PEG link programming.

The 2026-12-26 coreboot update fixes two S3-resume defects found after the
first release: a fitted GPU that did not answer during resume could be mistaken
for an empty slot and skip the needed platform reset, and an old diagnostic
hook could overwrite or stall the OS wake vector. The update also remembers
whether an MXM card was fitted, so an empty slot does not pay the same reset
cost as a real card.

Validation status:

- **820-2828:** the diagnostics-off firmware payload was externally flashed
  as a full-chip bench image and verified on the Ivy i5-3450 bench board in a
  cardless configuration. Two power-ons reached DietPi in 56 and 57 seconds,
  and 4/4 Linux S3 cycles resumed with no extra GPU reset or USB root-hub
  power loss. Earlier production-lineage validation also covered Venus XT
  carded boot, but do not treat that as a new GPU-compatibility promise.
- **820-3126:** the instrumented validation build was internally flashed and
  verified on the real 820-3126 with its installed Sandy i7-2600S and AMD
  Venus XTX. It passed 6/6 Linux S3 cycles and 6/6 macOS unattended wake
  tests; the preceding resume-fix build passed 12/12 Linux S3 cycles and 40/40
  macOS RTC wakes. A full-chip image carrying that same validation coreboot
  region was then written as a complete 8 MiB chip image, verified, read back
  in full, cold-booted after AC removal, and passed another 6/6 Linux S3
  cycles. macOS sleep was not rerun after the whole-chip write. The shipped
  image is the production diagnostics-off counterpart of that validated line;
  a confirmation flash of the stripped configuration is still pending. No Ivy
  CPU has been physically tested in this machine, but Ivy is expected to work
  because the 820-3126 port shares the same coreboot codebase and native
  memory-init path as the proven 820-2828 port. Treat that as expectation, not
  proof, until tested.

The public coreboot files are deterministic release compositions rather than
raw live-machine backups. Exact byte provenance is documented in
`coreboot-patches/README.md`; the validation summary above describes the
hardware-tested firmware configurations without copying post-boot runtime
state into the release.

Windows on coreboot has not been tested on either board; testers are needed.
Linux is the proven direct-boot path, and macOS requires OpenCore in the boot
chain.

### Why ME7 is intentional in the coreboot images

The coreboot production images use board-appropriate Intel ME 7.0.1193.0
regions. An ME 8.1.70.1590-coreboot experiment was bisected as the sole cause
of the macOS S3 failure: it ran in Recovery/Image Failure even on cold boots,
while otherwise identical ME7 images resumed correctly. ME 8.1 remains part of
the separate Apple EFI compromise, but it must not be transplanted into these
coreboot images.

### coreboot payload and turbo policy

The embedded payload is the project’s `imac12-generic` UEFIPayload build. Its
important production fix is a USB-settle loop: it waits for chained-hub USB
enumeration to stop growing before creating boot options. The earlier one-shot
scan could leave a bootable USB stick invisible and make a good firmware image
appear not to boot. The payload contains no MXM-card-specific content.

The coreboot firmware does not raise turbo ratios or write maxbins-style turbo
MSRs. Firmware-side 0xff turbo requests were a real defect because they could
be reflected into ACPI `_PSS` data consumed by macOS. The final firmware keeps
factory-fused MSRs; any Linux userspace turbo experiment is outside the
firmware image and outside this release.

### Diagnostic strip

`CONFIG_IMAC_DIAGNOSTICS` defaults off and is off in both release images. The
production images contain no S3 canary, GPU probe, CMOS breadcrumb, scan-bus,
or SMI-recording instrumentation. The underlying hardware workarounds listed
above are functional code and remain enabled.

## Personalize Apple EFI before flashing

You need:

1. the correct sanitized Apple EFI template for the desired lineage
2. a complete 8 MiB SPI backup/source image from the same physical machine
3. Python 3, with no third-party packages required

Example:

```sh
python3 tools/personalize_firmware.py \
  firmware/apple-efi-imac12_2-r27-asus4102-nvidia-goponly.sanitized.bin \
  /path/to/my-fullchip-backup.bin \
  imac12_2-r27-personalized.bin
```

The script copies only the required machine-specific Apple regions:

- the complete NVRAM/Apple identity volume
- the two per-machine boot-block firmware volumes at the top of flash

It validates image size and basic firmware-volume/store structure. It cannot
know whether the source image really came from the correct physical board —
that remains your responsibility. The output is machine-specific and private.

## Verify the release

After cloning or downloading the repository, run:

```sh
sha256sum -c SHA256SUMS
python3 tools/verify_release.py
```

The verifier checks that:

- exactly six images are present
- their SHA-256 hashes match [`firmware/manifest.json`](firmware/manifest.json)
- coreboot images have Intel flash descriptors and nonblank low platform regions
- coreboot production images do not contain the former diagnostic string markers
- all intended Apple identity/private-data regions are erased to `0xff`
- no Apple-serial-like or UUID-like ASCII strings are present in the images
- no local development-machine paths leaked into the text release files

During preparation, every Apple template was round-trip tested: personalizing
it with the original machine image reproduced the corresponding validated
pre-sanitization image byte-for-byte. The two coreboot release images are
deterministic release compositions: clean static bytes through the MRC-cache
region plus bytes from `0x610000` onward (the FMAP block and new COREBOOT
area). Their exact composition and validation-twin
relationship are documented in
[`coreboot-patches/README.md`](coreboot-patches/README.md).

## Flashing and recovery

There is no universally safe flashing command. Chip type, clip quality, board
power state, programmer voltage, and whether the PCH still owns the SPI bus all
matter. A typical external-programmer workflow is:

1. remove power and follow the correct discharge/standby procedure for the board
2. read the chip twice and compare hashes before erasing anything
3. preserve one verified backup offline
4. write the correct full-chip image at a conservative SPI speed
5. verify by reading back or using your programmer's verification mode
6. first-boot with a recovery path still attached

For coreboot, “the correct full-chip image” is the matching `.fullchip.bin`.
For Apple EFI, it is the output of `tools/personalize_firmware.py`.

If the board does not power on, do not keep cycling it blindly. Re-read the
flash, compare it with the intended image, and return to the known-good backup
if necessary.

## coreboot source and rebuilds

The coreboot port is supplied as a curated patch against the upstream coreboot
`26.09` tag. The custom UEFIPayload changes are supplied separately because
they live in the mrchromebox EDK2 repository rather than in coreboot:

- [`coreboot-patches/imac12x-coreboot-26.09-port.patch`](coreboot-patches/imac12x-coreboot-26.09-port.patch)
- [`edk2-patches/imac12x-edk2-uefipayload-imac12-generic.patch`](edk2-patches/imac12x-edk2-uefipayload-imac12-generic.patch)
- [`coreboot-configs/config.apple_imac12_2_820_2828`](coreboot-configs/config.apple_imac12_2_820_2828)
- [`coreboot-configs/config.apple_imac12_1_820_3126`](coreboot-configs/config.apple_imac12_1_820_3126)

See [`coreboot-patches/README.md`](coreboot-patches/README.md) for rebuild
instructions and exact source provenance. The coreboot patch includes the
mainboard port, USB EHCI-debug handling, optional diagnostic instrumentation,
S3 resume hardening, DRAM-reset-gate work, GPU/PCIe probing, Thunderbolt-port
handling, RTC-well CMOS scrubbing, PEG link programming, and related support
code. The EDK2 patch includes the production USB-settle boot-option fix and
the generic no-card-content iMac12,x payload behavior.

A normal coreboot build is not itself a full flash image. To construct one,
splice the new top-2-MiB coreboot portion under the lower 6 MiB from the
matching released `.fullchip.bin` image. The released coreboot images already
have the correct full-chip layout and can be used directly on matching boards.

Both released coreboot configurations have USB debug disabled and
`CONFIG_IMAC_DIAGNOSTICS` off. During development, the validated 820-2828
bench build used pre-RAM FT232H USB debug on EHCI index 2 / the camera-side
USB tap. The production release avoids claiming that port so camera-equipped
machines are not exposed to that debug infrastructure. With USB debug off and
diagnostic instrumentation stripped, post-boot firmware visibility is primarily
through the ordinary CBMEM console (for example `cbmem -1` under Linux).

## Bench automation

Much of the firmware testing behind this release was driven by an AI-assisted
automation pipeline rather than manual power cycling alone. The bench setup
automated SPI flashing, serial/debug capture, power-button control, boot
checks, reboot loops, and sleep/resume experiments so failures could be
captured and reproduced systematically.

That bench hardware has since been consolidated into
[Pico iMac DevTool](https://github.com/protocold/pico-imac-devtool), an
RP2040-based tool combining a flashrom/flashprog-compatible SPI programmer,
an RX-only serial monitor, remote power-button control, and a power-state
interlock. It is not required to use the images here, but it is the reference
toolchain for repeatable bench testing and recovery.

## Choosing an Apple EFI variant

The Apple EFI choice has two independent axes: the memory trainer and the
GPU/wake behavior.

### GPU/wake behavior

| GPU/wake variant | ASUS 4102 memory trainer | Apple 2012 MemoryInit |
|---|---|---|
| **NVIDIA / no wake reset** | `r27` | `r29N` |
| **AMD GCN / wake reset + Thunderbolt rail** | `r28` | `r29A` |

“AMD GCN” means GCN1-3 MXM cards such as the W6170M that can lose the GPU
across stock macOS sleep/wake. Those variants add a once-per-wake platform
reset, stale-wake guard, and Thunderbolt-rail cycle. “NVIDIA / no wake reset”
means NVIDIA MXM cards or any machine whose GPU already survives stock
sleep/wake; those variants keep the simpler wake path.

These labels describe intended use, not strict compatibility. If sleep/wake GPU
behavior does not matter, the simpler no-wake-reset variant is the cleaner
experiment. For other AMD GPUs outside GCN1-3, the no-wake-reset variant is
also the reasonable experimental starting point, but that use is untested.

### Memory trainer

- **ASUS 4102:** an adapted desktop-board memory-reference-code module. The
  ASUS P8Z68-V LE donor line was selected because it was the only Z68
  motherboard firmware line we found that added Ivy support to a Sandy-era
  board; Ivy support appeared in ASUS BIOS 3702, and 4102 provided the newer
  trainer used in the final port. The target 2011 iMacs are also Z68/Cougar
  Point based, so this was a same-chipset-generation donor rather than a
  later-platform trainer. The final porting work focused on correct dual-rank
  DDR3-1600 training and normal Apple boot/sleep integration.
- **Apple 2012 MemoryInit:** Apple's own Ivy-generation memory-init module
  running through a compatibility layer. This branch is architecturally
  attractive because the trainer comes from Apple's own next-generation iMac
  firmware, but it was also a very difficult binary integration. It became
  tractable because the project's hardware iteration/automation pipeline and
  the lessons from the coreboot and ASUS MRC branches were already in place.

Neither memory-trainer choice implies a GPU choice. Pick the memory-init branch
you want to experiment with, then pick `r27`/`r29N` or `r28`/`r29A` according
to the GPU/wake table above.

## Acknowledgements

- **m0bil** — for prior patches, ideas, research notes, documentation, and
  testing. His publicly documented iMac UEFI work provided important starting
  points for the Apple EFI lineage.
- **Ausdauersportler** — for testing and advice, including real-machine
  feedback that shaped the F000/ASUS memory-training lineage and exposed
  problems that bench-only work would have missed.
- **The wider MacRumors community** — including StephN999, Petri Krohn, and
  many others — for the public research, experiments, discussion, and shared
  knowledge around these machines that helped make a project like this
  possible.

## Legal and licensing notes

This repository contains several different kinds of material:

- New documentation and helper scripts are provided under the MIT license.
- coreboot source patches remain subject to the licenses of the upstream
  coreboot files they modify, generally GPLv2 with some permissively
  licensed components. The EDK2/UEFIPayload patch remains subject to the
  licenses of the upstream EDK2 files it modifies. These patches are provided
  so the coreboot binaries are accompanied by corresponding source-level
  changes.
- Intel ME firmware and other proprietary firmware components included in the
  full-chip images remain proprietary.
- Apple firmware components remain proprietary. The Apple EFI templates are
  experimental preservation/research artifacts for owners of the supported
  hardware; no rights in Apple or Intel code are granted by this repository.

If you redistribute personalized Apple images, remember that they may contain
both proprietary firmware and private machine identity data.

## Project story

See [`docs/JOURNEY.md`](docs/JOURNEY.md) for a narrative history: the false
starts, the USB-debug-port hunt that finally gave the project eyes, the S3
memory-reset problem, the board-specific coreboot work, and the long road from
early Apple CPUID patches to working Ivy memory training.
