# MoaiRecovery (TWRP Classic)

A separate CWM-inspired front page for TeamWin Recovery: high-contrast monospace labels, a blue selection bar, and an intentionally plain menu. It uses existing TWRP backup, restore, sideload, and reboot pages rather than reimplementing those operations. The front page has no wipe shortcut; entering Restore, Reboot, or Sideload still opens TWRP's existing UI, not an immediate operation. About shows the actual TWRP build identifier.

## Integrate

After syncing TWRP 12.1 and before building a portrait recovery target:

```sh
python3 /path/to/twrp-classic/apply_classic.py /path/to/android/bootable/recovery --check
python3 /path/to/twrp-classic/apply_classic.py /path/to/android/bootable/recovery
```

Use a clean source worktree. To remove the menu, restore that source tree's `gui/theme/common/portrait.xml` from Git, after making sure there are no unrelated edits. Neither this tool nor this repo modifies the Ceres device tree.

Front-page bindings: volume up/down change the blue selection, short power opens it; touch remains available. Only the Classic front page and its log/about panels are themed; stock workflows still use native TWRP controls. ADB Sideload is not equivalent to enabling or verifying an ADB shell. Production key behavior and downstream UI still need validation in QEMU before any device evaluation. No flashable image is included.

Classic is an independent theme project, not affiliated with ClockworkMod or Team Win. It uses the upstream TeamWin portrait theme, fonts, and recovery interface; no ClockworkMod assets are distributed. The generator is GPL-3.0-or-later, matching upstream TWRP's license.

MoaiRecovery uses an original ASCII stone face and one highlighted text row. Install ZIP opens the stock installer and Advanced → Wipe opens stock TWRP’s confirmation flow. No partition operation runs from the menu itself.
