# coreboot and payload source patches

Two patches are needed to describe the released coreboot images at source level:

- `coreboot-patches/imac12x-coreboot-26.09-port.patch` — the iMac12,x coreboot
  mainboard port against upstream coreboot `26.09`
- `edk2-patches/imac12x-edk2-uefipayload-imac12-generic.patch` — the matching
  generic iMac12,x UEFIPayload changes against mrchromebox EDK2 commit
  `1d840d4e6ed0e9a13fee47936c330f4f0cbf6510`

The coreboot patch head is:

`adc6248b694e29e9d182704a9a51e598214d92c3` (`sb/intel/bd82x6x: remove redundant PM_SREF_CONFIG write in sleep SMI`)

It includes the mainboard port, USB EHCI-debug infrastructure used during
development, optional diagnostic instrumentation, S3 resume hardening,
DRAM-reset-gate handling, GPU strap probing/healing, PEG link programming,
Thunderbolt/Light Ridge power handling, RTC-well CMOS scrubbing, board-variant
audio selection, and the production turbo policy.

## Exact binary/source provenance

The released binaries were validated before the final `adc6248b694` cleanup
commit:

- the 820-3126 image embeds `26.09-15-g7e9d5f0421b5`
- the 820-2828 image embeds `26.09-14-g4c482a34881e-dirty`; that build's tree
  content was later committed as `7e9d5f0421b`

`adc6248b694` removes a PM_SREF_CONFIG write that was measured on both Sandy
and Ivy to duplicate the register's power-on value exactly. It is therefore a
behavior-neutral source cleanup, but the exact validated binaries still contain
the redundant write. Do not mistake this one-commit delta for a validation
contradiction.

The supplied config files are the exact embedded configurations extracted from
the two release images:

- `coreboot-configs/config.apple_imac12_2_820_2828`
- `coreboot-configs/config.apple_imac12_1_820_3126`

They have USB debug disabled and `CONFIG_IMAC_DIAGNOSTICS` off. Both use the
`imac12-generic` UEFIPayload branch name and pin `CONFIG_PAYLOAD_FILE` to the
historical objdir path used to prevent accidental reuse of a stale payload.
That path is part of the preserved build provenance, not a recommendation for
a new directory layout.

## Payload patch

The released images use the `imac12-generic` UEFIPayload build. The important
production change is a USB-settle loop: chained-hub USB enumeration often
finishes after EDK2's first `ConnectAll`, so a single-pass boot-option refresh
can build no USB boot option and make a good firmware image appear not to boot.
The payload waits until the USB handle count is quiet for two consecutive
400 ms polls, capped at about four seconds, before refreshing boot options.

The final payload contains no MXM-card-specific embedded content. Its archived
reference build in the project was:

`UEFIPAYLOAD-prod-20261224.fd` SHA-256
`18f62b4f2cff4c6656df7820a8530698579e2d257bee3c885b69bb8175639eb9`

The payload patch base and result are:

- base: `1d840d4e6ed0e9a13fee47936c330f4f0cbf6510`
- project branch head: `eeaa74c8ae6535502efae9f99d5d2af3efe96cf6`

Both patches were dry-run tested against their stated bases during release
preparation.

## Rebuild outline

A normal coreboot build is **not** a standalone flash image. It produces a
`coreboot.rom` whose meaningful content belongs in the top 2 MiB of the 8 MiB
flash. The released `.fullchip.bin` images are already complete for their exact
board models and are the recommended artifacts to flash.

For source inspection or a controlled rebuild, the outline is:

```sh
git clone https://review.coreboot.org/coreboot.git
cd coreboot
git checkout 26.09
git apply /path/to/imac12x-coreboot-26.09-port.patch

# Preseed the payload workspace because imac12-generic is a local project
# branch, not a branch in the public mrchromebox repository.
mkdir -p payloads/external/edk2/workspace
git clone --recurse-submodules https://github.com/mrchromebox/edk2 \
  payloads/external/edk2/workspace/mrchromebox
cd payloads/external/edk2/workspace/mrchromebox
git checkout -b imac12-generic 1d840d4e6ed0e9a13fee47936c330f4f0cbf6510
git apply /path/to/imac12x-edk2-uefipayload-imac12-generic.patch
git add -A
git -c user.name="iMac12x local build" -c user.email="imac12x-build@localhost" \
  commit -m "Apply local iMac12x UEFIPayload patch"
cd ../../../../..

cp /path/to/coreboot-configs/config.apple_imac12_2_820_2828 .config
make olddefconfig
make -j"$(nproc)"
```

For the 21.5-inch board use `config.apple_imac12_1_820_3126` instead. Exact
reproduction can depend on toolchain and EDK2 submodule state; compare the
payload and final CBFS contents rather than assuming success from a completed
build alone.

To make a flashable rebuilt image, splice the new top-2-MiB coreboot portion
under the lower 6 MiB from the matching released `.fullchip.bin` image. Never
flash a bare `build/coreboot.rom` as a complete chip.

## Production policy notes

- The release images intentionally use board-appropriate Intel ME 7.0.1193.0
  regions. The cleaned ME 8.1 experiment was root-caused as the coreboot macOS
  S3 regression and must not be transplanted into these images.
- Firmware does not write turbo-ratio MSRs. The final production policy keeps
  factory-fused ratios; raised maxbins-style experiments belong outside the
  firmware, if at all.
- `CONFIG_IMAC_DIAGNOSTICS` gates the former CMOS breadcrumbs, S3 register
  dumps, DRAM canary, GPU probe, scan-bus telemetry, and SMI recording. It is
  off in production. The functional hardware workarounds remain unconditional.
- Windows on coreboot has not been tested on either board; careful reports are
  welcome.
- If macOS is the desired operating system, OpenCore must be part of the boot
  chain on top of coreboot. Linux can boot without OpenCore.
