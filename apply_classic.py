#!/usr/bin/env python3
"""Install the MoaiRecovery front page into a TWRP 12.1 source checkout."""
from pathlib import Path
import argparse
import re
import xml.etree.ElementTree as ET

ITEMS = (
    ("Install ZIP", "install"),
    ("View live log", "classic_log"),
    ("Backup", "backup"),
    ("Restore", "restore"),
    ("ADB sideload", "sideload"),
    ("Advanced", "classic_advanced"),
    ("Reboot", "reboot"),
    ("About", "classic_about"),
)
MARKER = "<!-- TWRP Classic starter: generated -->"


def navigate(target):
    page_action = f'<action function="page">{target}</action>'
    if target == "install":
        return ('<actions><action function="queueclear"/>'
                '<action function="set">tw_selectimage=0</action>'
                + page_action + '</actions>')
    return page_action


def key_action(key, target):
    return f'<action><touch key="{key}"/>{navigate(target)}</action>'


def menu_row(text, target, y, selected=False):
    bar = (f'<fill color="#145DA0"><placement x="32" y="{y}" w="1016" h="105"/></fill>'
           if selected else "")
    prefix = "&gt; " if selected else "  "
    touch = f'<action><touch x="32" y="{y}" w="1016" h="105"/>{navigate(target)}</action>'
    return bar + label(prefix + text, y + 22) + touch


def label(text, y, color="#FFFFFF"):
    return (
        f'<text><placement x="48" y="{y}"/>'
        f'<font resource="fixed" color="{color}"/><text>{text}</text></text>'
    )


def page(name, content):
    return (
        f'<page name="{name}">\n'
        '<background color="#090C10"/>\n'
        + '\n'.join(content)
        + '\n</page>'
    )


def menu_name(index):
    return "main2" if index == 0 else f"classic_highlight_{index}"


def render():
    pages = [MARKER]
    for index, (_, target) in enumerate(ITEMS):
        rows = [
            label(".----.", 95, "#7DC7FF"),
            label("| _  |__   MOAI RECOVERY", 145, "#7DC7FF"),
            label("|  |___/   TWRP CLASSIC", 195, "#7DC7FF"),
            label("L----J", 245, "#7DC7FF"),
            label("VOL: MOVE  |  POWER: SELECT", 333, "#AABBCD"),
        ]
        rows.extend(
            menu_row(name, dest, 428 + 123 * i, i == index)
            for i, (name, dest) in enumerate(ITEMS)
        )
        rows.extend([
            key_action("volup", menu_name((index - 1) % len(ITEMS))),
            key_action("voldown", menu_name((index + 1) % len(ITEMS))),
            key_action("power", target),
        ])
        pages.append(page(menu_name(index), rows))
    back = [menu_row("Back to menu", "main2", 1650, True), key_action("back", "main2"), key_action("power", "main2")]
    pages.append(page("classic_about", [label("MOAI RECOVERY / ABOUT", 150, "#7DC7FF"), label("TWRP build: %tw_version%", 340), *back]))
    pages.append(page("classic_log", [label("RECOVERY LOG", 120, "#7DC7FF"), '<console style="console"><placement x="48" y="245" w="984" h="1320"/></console>', *back]))
    pages.append(page("classic_advanced", [label("MOAI RECOVERY / ADVANCED", 150, "#7DC7FF"),
                                           menu_row("Wipe (stock confirmation)", "wipe", 405),
                                           menu_row("Back to menu", "main2", 550, True),
                                           key_action("back", "main2"), key_action("power", "main2")]))
    return '\n'.join(pages)


def transform(source):
    if MARKER in source:
        return source
    parsed = ET.fromstring(source)
    names = [item.attrib["name"] for item in parsed.findall("./pages/page")]
    needed = {"main2", "wipe"} | {target for _, target in ITEMS if not target.startswith("classic_")}
    if not needed.issubset(names) or any(name.startswith("classic_") for name in names):
        raise ValueError("Upstream portrait page layout does not match Classic prerequisites")
    updated, count = re.subn(r'<page name="main2">.*?</page>', lambda _: render(), source, flags=re.S)
    if count != 1:
        raise ValueError("Expected exactly one main2 page")
    ET.fromstring(updated)
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recovery_source", type=Path, help="path to bootable/recovery (upstream source checkout)")
    parser.add_argument("--check", action="store_true", help="verify compatibility without writing")
    options = parser.parse_args()
    path = options.recovery_source / "gui/theme/common/portrait.xml"
    original = path.read_text()
    result = transform(original)
    if result == original:
        print("Classic theme is already present")
    elif options.check:
        print(f"Compatible: {path}")
    else:
        path.write_text(result)
        print(f"Installed Classic portrait menu: {path}")


if __name__ == "__main__":
    main()
