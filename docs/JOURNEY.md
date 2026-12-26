# The journey: Ivy Bridge on a 2011 iMac

This is the story behind the firmware in this repository. It is the result
of many sleepless nights and more than 500 flashes across two firmware
lineages. It is deliberately written for people who are interested in the arc
of the project rather than in every internal experiment number. Many more
false starts, diagnostic builds, dead ends, and small corrections existed
than are described here; the important part is how the working answer emerged.

## The goal

The 2011 iMacs were designed around Sandy Bridge. Ivy Bridge CPUs are closely
related, fit the same socket, and in some cases offer useful performance or
power improvements. The obvious question was simple: could a 2011 iMac be
made to accept one?

The answer turned out to be yes — but not because of a single clever byte
patch.

There were two independent ways to attack the problem:

1. replace the firmware architecture with coreboot, where memory training and
   platform initialization could be controlled in the open
2. keep Apple's firmware architecture and teach it how to initialize an Ivy
   memory controller without breaking the rest of the machine

Both eventually worked. They are very different kinds of success.

## False starts: it was never just a CPUID check

The Apple work began with the hope that the firmware merely rejected Ivy CPUIDs.
Static analysis quickly showed a deeper problem: Apple's 2011 memory-init code
was written for Sandy Bridge. Even if the CPU was allowed to enter the boot
flow, the memory controller still had to be trained correctly.

Early candidates combined microcode updates, Management Engine changes, CPUID
gate patches, and fragments of newer firmware. Some were intellectually
interesting. None was the missing master key.

This was an important lesson: the project was not really about making the CPU
execute. It was about memory initialization, platform policy, power management,
sleep state, graphics policy, ME communication, and all the places where those
systems meet.

## coreboot begins as the “simple” alternative

The coreboot port looked more straightforward at first. coreboot already had
support for the relevant Intel platform generation, so the job became board
bring-up: clocks, GPIOs, PCIe, memory, payloads, consoles, and the iMac's
particular quirks.

Early progress was real but fragile. Images compiled. Some booted. Some only
proved that the board could still be recovered externally. The internal display
was not a reliable success signal: these machines route the panel through the
discrete graphics path, so a perfectly live machine could look dead if graphics
initialization had not happened yet.

Networking, SSH, serial output, and eventually USB debug became the real eyes
of the project.

## The USB-debug hunt: when the project finally gained eyes

One of the most important detours had nothing to do with Ivy Bridge directly.
It was the hunt for a working early-debug console.

The obvious approach was to use coreboot's USB debug capability on a rear USB
socket. That failed. Every rear socket was tried. The receiver side was proven
with loopback tests, so the problem was not simply a bad adapter or terminal
configuration. Schematic analysis explained the failure: the rear ports were
behind a USB hub, not wired as the direct chipset debug port needed for early
firmware output.

Several increasingly elaborate firmware builds tried to work around the
uncertainty. Direct attempts on another board-internal USB pair produced only
transient fragments. Because the USB console could not debug itself, an SPI
flash console was added as a second, independent channel. That extra evidence
finally identified the correct controller and debug-port combination.

The working answer was not intuitive. It involved the second EHCI controller,
the correct controller-local debug-port index, and a physical tap on the
camera-side USB pair. Naming made the problem worse: board pin-pair labels,
Intel datasheet port labels, and controller-local root-port numbers did not
line up in the way one might expect.

When the first complete capture finally arrived, it ran from the earliest
bootblock messages all the way through the payload handoff. That was the moment
the project stopped being blind. Later work also had to prevent SeaBIOS and
EDK2 from resetting the debug controller during payload startup; otherwise the
carefully discovered console disappeared exactly when it became useful.

The elapsed cost of this detour was roughly two months, though not continuous
work. It was worth it. Nearly every later root-cause analysis depended on
visibility that this debugging path made possible.

## The first Ivy proof — and then a dead board

Once the console worked, coreboot produced the first solid proof that Ivy could
boot on the 820-2828 board. That changed the project from speculation into
engineering.

Then the original test board died at the board power-sequencing level. It was
not a firmware failure that could be patched away. A replacement board became
the new bench machine, and the project continued.

This is one reason external flashing and recovery were never optional. Firmware
development on real hardware is not a purely software activity. Boards wear
out, clips slip, power sequencing misbehaves, and sometimes the machine simply
does not come back.

## The long S3 mystery

Suspend/resume became one of the hardest coreboot problems. Short sleeps often
worked. Long sleeps corrupted state in inconsistent ways. Instrumentation added
to diagnose the problem sometimes changed the result. At one point the very
memory needed to inspect resume behavior was itself decaying, producing evidence
that looked meaningful but was really a symptom.

The final answer was physical and board-specific. A GPIO involved in isolating
the memory-reset path had to be driven correctly while entering S3. Without
that isolation, the DIMMs could fall out of self-refresh when the CPU-side
reset collapsed. Memory then decayed on residual charge. Short sleeps sometimes
survived by luck; longer sleeps did not.

Even after the correct signal was identified, writes inside the sleep path
could intermittently be dropped. The final implementation verified and retried
the write. Once that was in place, memory-retention canaries survived short and
long sleeps, Linux resumed cleanly, and the long confusing S3 evidence suddenly
made sense.

Later a second S3 regression appeared. This one was not caused by the memory
fix at all. Persistent RTC-well state left behind by Apple-firmware experiments
could poison a later coreboot boot. Removing the coin cell proved the mechanism.
The final coreboot images therefore include a conservative CMOS scrub on normal
boots, making them robust against leftover state from other firmware lineages.

## Apple EFI: from transplant fantasy to compatibility architecture

While coreboot advanced, the Apple firmware line went through its own
maturation.

The breakthrough was not to paste a newer BIOS wholesale into Apple's firmware.
That approach is brittle and cannot speak Apple's language. The working design
kept Apple's boot flow intact and inserted an Ivy-capable memory-training
engine behind a compatibility layer.

Sandy Bridge CPUs continued using Apple's original memory initialization. Ivy
Bridge CPUs were routed to the replacement training path. The adapter then had
to translate training results into the memory objects, handoff blocks, NVRAM
state, S3 resume data, ME notifications, and platform policy expected by the
rest of Apple's firmware.

This is why the final Apple images are best understood as a controlled binary
integration rather than as a traditional firmware “mod”. They are reverse
engineering plus architecture.

## ASUS memory training: the difference between booting and training well

The first useful Ivy-capable donor memory-training engine came from an ASUS
desktop-board firmware generation. The ASUS P8Z68-V LE line was selected
because it was the only Z68 motherboard firmware line we found that added Ivy
support to a Sandy-era board; Ivy support appeared in BIOS 3702. That made it
especially relevant because the 2011 iMacs are also Z68/Cougar Point based.
That donor made the Apple breakthrough possible and was tested on real
machines in this project and by Ausdauersportler. That testing mattered: the
branch was real firmware, not a paper exercise. Its limitation was narrower
but important. A pair of dual-rank DDR3-1600 DIMMs could appear to train,
train once, or respond to command-rate forcing, while still not being
genuinely stable.

That distinction mattered. A firmware that boots once is a demo. A firmware
that trains memory correctly across cold boots, warm reboots, and sleep cycles
is a product.

The final ASUS-derived branch moved to a newer memory-training module from the
same general family. Porting it required real adaptation: internal structures
shifted, encodings changed, entry points differed, and an unrelated firmware
volume-size detail briefly became the final boot blocker. Once corrected, the
new trainer handled the difficult 16 GB DDR3-1600 dual-rank kit properly at
1N and passed an 8 GB memory-stress run. That showed the port could handle the
configuration that had exposed the older generation's weakness.

## Apple's own 2012 memory init

A parallel branch used Apple's own Ivy-generation memory-init module. This was
elegant: instead of borrowing training logic from an ASUS board, use the memory
init Apple itself shipped for the next-generation iMac. It was also very
difficult — the kind of port many people might attempt, but much easier to
imagine than to finish.

Making it run inside the 2011 firmware required cache-as-RAM space,
interface adaptation, sleep-memory handling, checksum integration, boot mode
handling, and careful preservation of Apple's expected CPU routing. The
result did boot and passed useful validation, including correct memory speed,
sleep/resume, turbo retention, and Apple checksum behavior. Its Apple-native
memory-init architecture also makes it one of the most elegant results of the
project.

The branch became tractable because the project did not start it empty-handed.
By then the hardware iteration and automation pipeline was already in place:
repeatable external flashing, power control, serial/logging capture, and rapid
test cycles. The coreboot port and ASUS MRC work had also exposed many of the
memory-training, sleep-state, board-power, and validation traps in advance.
That accumulated infrastructure and knowledge accelerated the Apple 2012 port.
It did not make the work easy; it made the difficulty attackable.

## Thunderbolt, GPUs, and other machine-specific traps

The iMac was never just a CPU and memory controller.

Thunderbolt had its own failure mode: the integrated Light Ridge chip could
enter a state where downstream configuration accesses escalated into machine
checks. The practical answer involved controlling the port's power/link
sequencing and, in some configurations, disabling or carefully managing the
path.

Graphics was another recurring trap. Different MXM cards behaved differently.
One could return from reboot with incorrect strap state, a broken ROM BAR, or
the wrong aperture size. coreboot eventually learned to detect bad straps,
force the platform through a controlled reset before memory initialization,
and recover unattended.

Both final firmware families also disable the Intel iGPU, matching the way
these machines are wired. In the Apple EFI line this is the m0bil-derived
platform-policy patch; it was the original Ivy cold-boot breakthrough because
it avoided the incompatible integrated-graphics/stolen-memory policy path. In
coreboot the mainboard devicetree sets `device ref igd off`, again treating the
machine as discrete-GPU-only and hiding the iGPU HDMI codec from the PCH HDA
link. The internal panel is behind the discrete graphics path, so the Intel
iGPU alone was never the correct display answer.

At another point a long display initialization problem turned out not to be a
PCIe-generation or coreboot regression at all. A Linux boot stick was applying
an ACPI override intended for a different card variant, supplying the wrong
VBIOS. Removing that mismatch made repeated boots pass immediately.

These episodes explain why the release notes are conservative. On this class of
machine, a firmware bit can be correct in isolation and still fail because a
GPU strap, ACPI table, Thunderbolt rail, or board-specific power sequence is
wrong.

## The smaller iMac joins the project

The 21.5-inch 820-3126 machine began as a secondary target but eventually
became a serious coreboot platform of its own. It reached Linux, internal eDP
through the Venus GOP, unattended recovery from bad GPU straps, and macOS High
Sierra through OpenCore/OCLP. That last point matters operationally: macOS on
coreboot requires OpenCore in the boot chain; coreboot/EDK2 by itself is not a
macOS boot environment. Audio required board-specific codec details;
macOS CPU initialization exposed a divide-by-zero caused by an unexpected ratio
configuration; power-state work eventually produced very good idle residency.

The final production-clean 820-3126 coreboot image was later validated on that
machine with its installed Sandy Bridge CPU: Linux cold boot and S3 worked, and
macOS 10.13.6 through OpenCore completed a same-session S3 resume. One important
limitation remains: no Ivy CPU was physically installed and tested in that
machine during the project. Because the 820-3126 port shares the same coreboot
codebase and native memory-init path as the proven 820-2828 port, Ivy is
expected to work there, but expectation is not proof. Windows on coreboot has
not been tested on this board.

The Apple EFI patch architecture is expected to be portable to a user's own
820-3126 firmware dump, but that Apple-side path has not been tested beyond
coreboot. No validated 820-3126 Apple image or one-click patcher is included in
this release; it remains future/experimental work.

## Production hardening before release

Turning the coreboot port into production images exposed a final set of problems
that normal Linux boot testing had not caught.

The first was deceptively simple. A nodebug build could reach the payload and
then appear dead because EDK2 performed one boot-device scan before USB devices
behind chained hubs had finished enumerating. Debug builds accidentally hid the
race because console output slowed the payload just enough. The production
payload now waits for USB enumeration to settle before creating boot options.
That fix mattered more than any cosmetic cleanup: without it, a correct firmware
image could look like a firmware failure.

The macOS investigation then produced a hard methodological lesson. An automated
boot harness initially appeared to prove several firmware theories, but the
OpenCore stick was configured to wait forever at its picker. The harness had no
positive control, so its negative results were not firmware evidence. Once the
boot chain and timing were corrected, the remaining real defects could be
separated from test artifacts.

Two real production defects survived that scrutiny. First, firmware attempts to
request maxbins-style turbo ratios could publish impossible CPU ratios through
ACPI or otherwise disturb macOS CPU power management. The final coreboot policy
is therefore simple: firmware leaves the turbo-ratio MSRs at factory-fused
values. Second, the cleaned ME 8.1 component that had seemed like the desirable
modern choice was not healthy in the coreboot environment. It entered ME
Recovery/Image Failure and was bisected as the sole cause of the macOS S3
failure. Otherwise identical images with healthy ME 7.0.1193.0 resumed
correctly. This is why the production coreboot images intentionally use ME7 even
though the separate Apple EFI lineage retains its own cleaned ME8 compromise.

The diagnostic machinery itself also had to be cleaned up. The DRAM-retention
canary originally wrote test patterns into memory that the firmware had already
offered to the OS; the diagnostic meant to observe corruption could create
corruption. It was first made read-only, then the entire diagnostic layer was
put behind `CONFIG_IMAC_DIAGNOSTICS`, default off. Production images compile
without the canary, GPU probe, CMOS breadcrumbs, scan-bus telemetry, and SMI
recording while keeping the functional hardware workarounds: CMOS scrub, GPU
strap healing, Thunderbolt power sequencing, sleep preparation, DRAM-reset-gate
handling, wake-status preservation, and PEG link programming.

The resulting production-clean images were the ones in the first public release.
The 820-2828 image was externally flashed and validated on the Ivy bench with
Linux cold boot and S3 resume. The 820-3126 image was validated on the real
machine with Linux boot, Linux S3, and macOS 10.13.6 same-session S3 resume
through OpenCore. Those were much stronger claims than the first nodebug
experiment, but they were still exact-board, exact-configuration claims rather
than universal compatibility promises.

## Post-release resume fixes

The first public coreboot images were not the end of the hardware story. The
real 820-3126 later hung once during unattended macOS S3 maintenance. The hang
point was not captured, so there was no honest single root cause, but comparing
the production branch with the earlier December build exposed two real resume
defects. A fitted GPU that failed to answer during resume could be mistaken for
an empty slot and skip the platform reset it needed. Separately, an old
diagnostic hook could overwrite the OS wake vector or stall resume for tens of
seconds when certain CMOS markers were present.

The fix removed that wake-vector/stall hook and made GPU recovery depend on
whether an MXM card was known to be fitted. The firmware now remembers that in
CMOS: a known-empty slot avoids needless recovery resets, while a known-fitted
card that does not answer still receives the bounded retry sequence. On the
820-3126, the diagnostics-on validation build passed repeated Linux S3 cycles
and macOS unattended wake tests. A full-chip image carrying that same
validation coreboot region was later written as a complete 8 MiB chip image,
verified, read back in full, cold-booted after AC removal, and passed another
six Linux S3 cycles. On the cardless 820-2828 bench, the diagnostics-off
build was externally full-chip flashed, reached Linux quickly on repeated
power-ons, and resumed without the extra GPU reset or USB root-hub power
loss.

The updated release ships the same functional source with diagnostics compiled
out on both boards. On 820-2828 that stripped configuration is the one that
received full-chip bench validation. On 820-3126 the whole-chip write test was
performed with the instrumented validation build, so the remaining gap is a
confirmation flash of the stripped production configuration, not the absence
of full-chip testing. That distinction is deliberate: the project has already
been burned by assuming that “almost the same firmware” is the same firmware.

One adjacent investigation also turned out not to be firmware. Slow or dead
macOS mouse/keyboard input after wake was traced to kext authentication waiting
on expired Apple certificate-revocation downloads, not to the resume fix. That
matters because USB re-enumeration after wake can expose operating-system
problems that look like firmware regressions.

## What “done” means

The project ended with two working families rather than one universal winner.

coreboot is the cleaner engineering artifact. It has source, repeatable build
inputs, board-specific recovery logic, and production-configuration images for
both boards. The current release disables USB debug and the former diagnostic
instrumentation, uses healthy ME7 regions, keeps factory CPU turbo state, and
retains the functional hardware workarounds. Both board lines now have
full-chip validation evidence; the remaining 820-3126 caveat is only that the
stripped production configuration still deserves its own confirmation flash.
coreboot is the path to choose when maintainability, transparency, or
macOS-on-coreboot experimentation matters.

The patched Apple EFI images are remarkable in a different way. They preserve
much more of the machine's original firmware behavior while adding Ivy memory
training behind a compatibility layer. They are the path to choose when
closest-to-stock behavior on Linux matters more than source-level cleanliness.

Neither result should be oversold. Not every Ivy SKU was tested. Not every DIMM
kit, GPU, operating system, or board revision was tested. macOS and Windows
were not broadly proven on the final Apple memory branches. Windows on
coreboot has not been tested; testers are needed. The rare pre-boot power-cycle
wedge was characterized but never fully root-caused. The 820-3126 machine has not
physically run Ivy, and the Apple-side 820-3126 adaptation remains untested.
These are experimental images: careful testing and feedback are part of what
happens next.

Those caveats are not signs of failure. They are the difference between an
honest hardware project and a marketing claim.

## Acknowledgements

This project built on work by people who shared what they knew instead of
leaving every implementer to rediscover it alone.

m0bil contributed prior patches, ideas, research notes, documentation, and
testing. His public iMac UEFI patches were important inputs to the Apple EFI
line, including work behind the flash-protection bypass/unlock, the 64-bit
PCIe address-space window for Windows UEFI, turbo-overclocking/maxbins, iGPU
disabling, and DDR3 frequency-limit handling. His testing contributed
materially to the project.

Ausdauersportler contributed testing and advice. His real-machine feedback
helped shape the F000/ASUS memory-training lineage and exposed problems that a
single local bench could not prove or disprove.

The wider MacRumors community also deserves thanks, including StephN999,
Petri Krohn, and many others. Their public research, experiments, discussion,
and shared knowledge around these machines formed part of the foundation on
which this project was built.

## Why this release is structured the way it is

The coreboot images are complete full-chip images. They contain no Apple
machine identity and can be flashed as-is when the exact board model matches.

The Apple EFI images are different. Their NVRAM, Apple identity stores, and
per-machine boot-block volumes are not safe or appropriate to publish, so those
regions are erased in the release templates. The personalization script puts
them back from the user's full-chip backup.

That extra Apple-specific step protects private machine data, reduces the
chance of cross-board identity mistakes, and makes the user confront the most
important rule of this project:

**Know exactly which board you are flashing, exactly which image you are
flashing, and exactly how you will recover if the first boot fails.**
