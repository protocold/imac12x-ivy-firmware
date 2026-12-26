# coreboot and payload source patches

Two patches describe the released coreboot images at source level:

- `coreboot-patches/imac12x-coreboot-26.09-port.patch` — the iMac12,x coreboot
  mainboard port against upstream coreboot `26.09`
- `edk2-patches/imac12x-edk2-uefipayload-imac12-generic.patch` — the matching
  generic iMac12,x UEFIPayload changes against mrchromebox EDK2 commit
  `1d840d4e6ed0e9a13fee47936c330f4f0cbf6510`

The coreboot patch head is:

`2f20d8b26f33a33454402075ac6b15763df4e39d` (`Documentation/apple: record the empty-slot test on the 820-2828`)

The last two commits in the patch are documentation-only. The effective
firmware-code head is:

`e299db1624026e28c382886b5b4b1f5205a1ad19` (`mb/apple/imac12_2: remember whether an MXM card is fitted`)

The patch includes the mainboard port, USB EHCI-debug infrastructure used
during development, optional diagnostic instrumentation, S3 resume hardening,
DRAM-reset-gate handling, GPU strap probing/healing and MXM-card-presence
retry logic, PEG link programming, Thunderbolt/Light Ridge power handling,
RTC-well CMOS scrubbing, board-variant audio selection, and the production
turbo policy.

The patch is curated for publication: local agent/workspace notes, saved config
snapshots, and unrelated GRUB2/U-Boot payload experiments are omitted. The two
release-relevant embedded configurations are supplied separately under
`coreboot-configs/` as described below.

## What changed in the 2026-12-26 coreboot update

Post-release testing on the real 820-3126 exposed one S3 hang. Comparison
with the earlier December build found two resume-path defects, neither proven
to be the sole cause of that hang but both real:

- a fitted GPU that did not answer during resume could be treated as an empty
  slot, causing the needed platform reset to be skipped
- an old diagnostic hook could overwrite the OS wake vector with `cli; jmp $`
  or stall resume for tens of seconds when certain CMOS markers were present

The update removes the wake-vector/stall hook from the production path, treats
a known fitted but non-answering GPU as needing recovery, and remembers in
CMOS whether an MXM card has been seen. A known-empty slot now avoids needless
S3 recovery resets; a known-fitted card still receives the bounded retry
sequence. The rules and test results are documented in the patch at
`Documentation/mainboard/apple/imac12_1-820-3126-s3.md`.

## Exact binary/source provenance

Both shipped images embed:

`26.09-18-gb463760c85ae-dirty`

That version string needs explanation. The builds were made while the
card-marker change was still uncommitted on top of `b463760c85ae`, so the
embedded Git describe string does not name `e299db16240`. The resulting
firmware code is equivalent to committed `e299db16240`; the later commits
`767a9b5c090` and `2f20d8b26f3` only update documentation.

The shipped full-chip images are deterministic release compositions, not raw
live-chip backups:

- bytes through the end of `RW_MRC_CACHE` (`0x60ffff`) come from the prior
  clean static board-specific release images, preserving the intended
  descriptor/ME/low-padding/MRC-cache layout rather than copying runtime state
  from a live machine
- bytes from `0x610000` onward — the FMAP block and `COREBOOT` CBFS area —
  come from the 2026-12-26 local coreboot builds

### 820-2828

Released image:

`coreboot-imac12_2-820-2828-resumefix-me7-2026-12-26.fullchip.bin`

SHA-256:

`d0077f484711193015e7c0d1598d2a808e9416fece6de7beeb090ecea1818a51`

Its COREBOOT content is byte-identical to the externally flashed validation
image `2828-flash.bin` (SHA-256
`9d5dd0416ee6ae3c93c90953f88497c613d08252cba7bcebda5b8c039aa22478`).
That validation image was a complete full-chip bench image assembled from the
bench machine's live low regions plus the new diagnostics-off coreboot build.
It was externally flashed, verified, reached DietPi in 56 and 57 seconds on
two power-ons, and passed 4/4 Linux S3 cycles with no extra GPU reset. The
public artifact substitutes the prior clean static low regions instead of
copying that bench machine's post-boot runtime state.

### 820-3126

Released image:

`coreboot-imac12_1-820-3126-resumefix-me7-2026-12-26.fullchip.bin`

SHA-256:

`3d31255f3feba18bdf5936de1b4d916b0d01851b4160ecfebb4740c49b2aeba7`

This is the diagnostics-off build. The corresponding diagnostics-on validation
image `3126-flash2.bin` (SHA-256
`3f69cfbf9826415adfd988984c74dc23a1730cfb9dd679fc476d985643a25fda`)
was internally flashed and verified on the real 820-3126. In the final
card-marker build it passed 6/6 Linux S3 cycles and 6/6 macOS unattended wake
tests; the preceding resume-fix build passed 12/12 Linux S3 cycles and 40/40
macOS RTC wakes.

A full-chip image carrying that same validation coreboot region,
`820-3126-healfix-20261226_fullchip.bin` (SHA-256
`00241cd9b64f7285bb537830ceb5a03484c8e7c3b2f031b13eef05ae381c9b4c`), was then
written as a complete 8 MiB chip image from Linux, verified, and separately
read back with every region matching, ME included. After AC removal it
cold-booted to Linux with ME 7.0.1193.0 Normal/No Error and passed another
6/6 Linux S3 cycles. macOS sleep was not rerun after that whole-chip write.
The shipped diagnostics-off build uses the same functional source and differs
in configuration by compiling out `CONFIG_IMAC_DIAGNOSTICS`; a confirmation
flash of that stripped production configuration is still pending.

The supplied config files are the exact embedded configurations extracted from
the two released images:

- `coreboot-configs/config.apple_imac12_2_820_2828`
- `coreboot-configs/config.apple_imac12_1_820_3126`

Both have USB debug disabled and `CONFIG_IMAC_DIAGNOSTICS` off. Both use the
`imac12-generic` UEFIPayload branch name and pin `CONFIG_PAYLOAD_FILE` to the
historical objdir path used to prevent accidental reuse of a stale payload.
That path is part of the preserved build provenance, not a recommendation for
a new directory layout.

## Payload patch

The released images continue to use the `imac12-generic` UEFIPayload build.
The important production change is a USB-settle loop: chained-hub USB
enumeration often finishes after EDK2's first `ConnectAll`, so a single-pass
boot-option refresh can build no USB boot option and make a good firmware
image appear not to boot. The payload waits until the USB handle count is
quiet for two consecutive 400 ms polls, capped at about four seconds, before
refreshing boot options.

The final payload contains no MXM-card-specific embedded content. Its archived
reference build in the project was:

`UEFIPAYLOAD-prod-20261224.fd` SHA-256
`18f62b4f2cff4c6656df7820a8530698579e2d257bee3c885b69bb8175639eb9`

The payload patch base and result are:

- base: `1d840d4e6ed0e9a13fee47936c330f4f0cbf6510`
- project branch head: `eeaa74c8ae6535502efae9f99d5d2af3efe96cf6`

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

To make a flashable rebuilt image, splice the new bytes from `0x610000`
onward — the FMAP block and top-2-MiB coreboot area — under the lower bytes
through `0x60ffff` from the matching released `.fullchip.bin` image. Never
flash a bare `build/coreboot.rom` as a complete chip.

## Production policy notes

- The release images intentionally use board-appropriate Intel ME 7.0.1193.0
  regions. The cleaned ME 8.1 experiment was root-caused as the coreboot macOS
  S3 regression and must not be transplanted into these images.
- Firmware does not write turbo-ratio MSRs. The production policy keeps
  factory-fused ratios; raised maxbins-style experiments belong outside the
  firmware, if at all.
- `CONFIG_IMAC_DIAGNOSTICS` gates the former CMOS breadcrumbs, S3 register
  dumps, DRAM canary, GPU probe, scan-bus telemetry, and SMI recording. It is
  off in both shipped images. The functional hardware workarounds remain
  unconditional.
- Windows on coreboot has not been tested on either board; careful reports are
  welcome.
- If macOS is the desired operating system, OpenCore must be part of the boot
  chain on top of coreboot. Linux can boot without OpenCore.
