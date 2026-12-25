#!/usr/bin/env python3
"""Reinsert per-machine data into a sanitized Apple EFI firmware template.

The Apple EFI images in this repository are deliberately not flashable: their
NVRAM/identity volume and per-machine boot-block volumes have been erased.
This script copies those regions out of a full 8 MiB SPI backup/source image
supplied by the user and writes a personalized image.

The coreboot images do not use this script. They are complete full-chip images
with no Apple machine identity and can be flashed as-is when the logic-board
model matches exactly.

This script performs structural checks, but it cannot prove that the source
image came from the correct physical board. Keep the output private: it is no
longer sanitized.
"""

import argparse
import hashlib
import sys
from pathlib import Path

SIZE = 0x800000
ERASED = 0xFF

APPLE_REGIONS = ((0x6D8000, 0x700000), (0x7E0000, 0x800000))
LEGACY_COREBOOT_BLANK_REGIONS = ((0x000000, 0x600000),)

APPLE_FV_OFFSETS = (0x6D8000, 0x7E0000, 0x7F0000)
APPLE_STORE_SIGNATURES = (
    (0x6D8048, b"$VSS"),
    (0x6E8048, b"$VSS"),
    (0x6FC048, b"$SVS"),
    (0x6FE048, b"$SVS"),
    (0x6FA000, b"Fsys\x01"),
    (0x6FA800, b"Gaid\x01"),
)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fail(message):
    raise SystemExit(f"error: {message}")


def read_exact(path, label):
    try:
        data = Path(path).read_bytes()
    except OSError as exc:
        fail(f"cannot read {label} {path!s}: {exc}")
    if len(data) != SIZE:
        fail(f"{label} must be exactly 8 MiB ({SIZE} bytes); got {len(data)} bytes")
    return data


def is_erased(data, regions):
    return all(byte == ERASED for lo, hi in regions for byte in data[lo:hi])


def check_template(template):
    if is_erased(template, LEGACY_COREBOOT_BLANK_REGIONS):
        fail(
            "this looks like an old erased coreboot template. Current coreboot release images "
            "are complete .fullchip.bin files and do not need personalization; use the file "
            "for the exact matching board model"
        )
    if not is_erased(template, APPLE_REGIONS):
        fail(
            "template does not have the expected erased Apple identity regions; "
            "use one of the apple-efi-*.sanitized.bin templates from firmware/, not an "
            "already-personalized image or a coreboot full-chip image"
        )


def validate_apple_source(source):
    problems = []
    for offset in APPLE_FV_OFFSETS:
        if source[offset + 0x28:offset + 0x2C] != b"_FVH":
            problems.append(f"missing UEFI firmware-volume header at {offset:#x}")
    for offset, signature in APPLE_STORE_SIGNATURES:
        if source[offset:offset + len(signature)] != signature:
            problems.append(f"missing Apple data-store signature {signature!r} at {offset:#x}")
    if problems:
        fail(
            "the Apple source image does not look like a complete compatible iMac EFI SPI dump:\n  - "
            + "\n  - ".join(problems)
            + "\nUse a full-chip backup from the target machine, not a partial capsule/update file."
        )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Copy per-machine Apple identity regions from a full-chip source image into a sanitized Apple EFI template."
    )
    parser.add_argument("template", help="sanitized Apple EFI template from firmware/")
    parser.add_argument("source", help="user-supplied full 8 MiB SPI backup/source image")
    parser.add_argument("output", help="personalized output image to create")
    parser.add_argument("--force", action="store_true", help="overwrite an existing output file")
    args = parser.parse_args(argv)

    template = read_exact(args.template, "template")
    source = read_exact(args.source, "source")
    outpath = Path(args.output)
    input_paths = {Path(args.template).resolve(), Path(args.source).resolve()}
    if outpath.resolve() in input_paths:
        fail("output must be a new file; refusing to overwrite the template or source image")
    if outpath.exists() and not args.force:
        fail(f"output already exists: {outpath}; pass --force to overwrite it")

    check_template(template)
    validate_apple_source(source)

    result = bytearray(template)
    for lo, hi in APPLE_REGIONS:
        result[lo:hi] = source[lo:hi]

    try:
        outpath.write_bytes(result)
    except OSError as exc:
        fail(f"cannot write output {outpath}: {exc}")

    print("template kind: apple")
    for lo, hi in APPLE_REGIONS:
        print(f"copied machine region: {lo:#x}-{hi:#x} ({hi - lo} bytes)")
    print(f"output: {outpath}")
    print(f"sha256: {sha256(result)}")
    print()
    print("IMPORTANT: this output now contains machine-specific Apple identity/NVRAM data.")
    print("Do not share it. Flash only to the machine that supplied the source image, and keep")
    print("an external-SPI recovery path available.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
