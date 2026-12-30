#!/usr/bin/env python3
"""Idempotent rebrand script for Carl Hub (fork of ImranR98/Obtainium)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

APP_NAME = "Carl Hub"
PACKAGE_ID = "app.carlhub.updater"
REPO_URL = "https://github.com/pentecosthub/carl-hub"
TEMP_ID = "pentecosthub_carl-hub_github.com"
CRIMSON_HEX = "0xFFC8232C"
CRIMSON_LIGHT = "#D42A34"
CRIMSON_DARK = "#7A1419"
OBSIDIAN_BG = "#EAE3E5"


def update_text(rel_path: str, transform) -> bool:
    path = ROOT / rel_path
    if not path.exists():
        print(f"[skip] missing {rel_path}")
        return False
    original = path.read_text(encoding="utf-8")
    updated = transform(original)
    if updated != original:
        path.write_text(updated, encoding="utf-8", newline="\n")
        print(f"[ok]   updated {rel_path}")
        return True
    print(f"[same] {rel_path}")
    return False


def rebrand_android() -> None:
    update_text(
        "android/app/src/main/res/values/string.xml",
        lambda s: re.sub(
            r'<string name="label">.*?</string>',
            f'<string name="label">{APP_NAME}</string>',
            s,
        ),
    )

    update_text(
        "android/app/build.gradle.kts",
        lambda s: re.sub(
            r'applicationId\s*=\s*"[^"]+"',
            f'applicationId = "{PACKAGE_ID}"',
            s,
        ),
    )

    update_text(
        "android/app/src/main/res/values/colors.xml",
        lambda s: re.sub(
            r'<color name="ic_launcher_background">.*?</color>',
            f'<color name="ic_launcher_background">{OBSIDIAN_BG}</color>',
            s,
        ),
    )

    def update_foreground_vector(s: str) -> str:
        s = re.sub(r'android:color="#9B58DC"', f'android:color="{CRIMSON_LIGHT}"', s, flags=re.IGNORECASE)
        s = re.sub(r'android:color="#321C92"', f'android:color="{CRIMSON_DARK}"', s, flags=re.IGNORECASE)
        # Scale up & center the foreground emblem so it fills ~84% of the visible 72dp launcher button
        # (upstream Obtainium draws it at ~61% width inside the 142.129 viewport).
        if 'android:scaleX="1.38"' not in s:
            s = re.sub(
                r'(<group\s+android:translateX="-30\.39437"\s+android:translateY="-54\.68043">)',
                (
                    '<group\n'
                    '        android:pivotX="71.0645"\n'
                    '        android:pivotY="71.0645"\n'
                    '        android:scaleX="1.38"\n'
                    '        android:scaleY="1.38"\n'
                    '        android:translateX="2.16"\n'
                    '        android:translateY="-1.34">\n'
                    '    \\1'
                ),
                s,
                count=1,
            )
            s = re.sub(r'(\s*</group>)\s*</vector>', r'\1\n    </group>\n</vector>', s, count=1)
        return s

    update_text("android/app/src/main/res/drawable/ic_launcher_foreground.xml", update_foreground_vector)


def generate_mipmaps() -> None:
    src = ROOT / "branding" / "carlhub" / "icon_source_1024.png"
    if not src.exists():
        print(f"[warn] missing {src}, skipping mipmap generation")
        return

    sizes = {
        "mipmap-mdpi": 48,
        "mipmap-hdpi": 72,
        "mipmap-xhdpi": 96,
        "mipmap-xxhdpi": 144,
        "mipmap-xxxhdpi": 192,
    }

    try:
        from PIL import Image  # type: ignore

        with Image.open(src) as img:
            img = img.convert("RGBA")
            for folder, px in sizes.items():
                dest = ROOT / "android" / "app" / "src" / "main" / "res" / folder / "ic_launcher.png"
                dest.parent.mkdir(parents=True, exist_ok=True)
                resized = img.resize((px, px), Image.Resampling.LANCZOS)
                resized.save(dest, format="PNG")
                print(f"[ok]   wrote {dest.relative_to(ROOT)} ({px}x{px})")
        return
    except ImportError:
        pass

    convert_bin = shutil.which("convert")
    if convert_bin:
        for folder, px in sizes.items():
            dest = ROOT / "android" / "app" / "src" / "main" / "res" / folder / "ic_launcher.png"
            dest.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(
                [convert_bin, str(src), "-resize", f"{px}x{px}", str(dest)],
                check=True,
            )
            print(f"[ok]   wrote {dest.relative_to(ROOT)} ({px}x{px}) via ImageMagick")
        return

    print("[warn] Neither Pillow nor ImageMagick 'convert' found; mipmaps not regenerated")


def rebrand_dart() -> None:
    def patch_settings_provider(s: str) -> str:
        s = re.sub(
            r"const String obtainiumTempId = '[^']+';",
            f"const String obtainiumTempId = '{TEMP_ID}';",
            s,
        )
        s = re.sub(
            r"const String obtainiumId = '[^']+';",
            f"const String obtainiumId = '{PACKAGE_ID}';",
            s,
        )
        s = re.sub(
            r"const String obtainiumUrl = '[^']+';",
            f"const String obtainiumUrl = '{REPO_URL}';",
            s,
        )
        s = re.sub(
            r"const Color obtainiumThemeColor = Color\([^)]+\);",
            f"const Color obtainiumThemeColor = Color({CRIMSON_HEX});",
            s,
        )
        s = re.sub(
            r"(ThemeSettings get theme \{[\s\S]*?)return ThemeSettings\.system;",
            r"\1return ThemeSettings.dark;",
            s,
            count=1,
        )
        return s

    update_text("lib/providers/settings_provider.dart", patch_settings_provider)

    def patch_main(s: str) -> str:
        s = re.sub(r"author:\s*'ImranR98'", "author: 'pentecosthub'", s)
        s = re.sub(r"name:\s*'Obtainium'", f"name: '{APP_NAME}'", s)
        s = re.sub(r"title:\s*'Obtainium'", f"title: '{APP_NAME}'", s)
        return s

    update_text("lib/main.dart", patch_main)

    update_text(
        "lib/pages/home.dart",
        lambda s: s.replace(
            "https://github.com/ImranR98/Obtainium/blob/main/README.md",
            f"{REPO_URL}/blob/main/README.md",
        ),
    )

    update_text(
        "lib/pages/settings.dart",
        lambda s: s.replace("{obtainiumSwatch: 'Obtainium'}", f"{{obtainiumSwatch: '{APP_NAME}'}}"),
    )

    update_text(
        "lib/pages/apps.dart",
        lambda s: s.replace("Obtainium - ${tr('appsString')}", f"{APP_NAME} - ${{tr('appsString')}}"),
    )


def rebrand_translations() -> None:
    rel = "assets/translations/en.json"
    path = ROOT / rel
    if not path.exists():
        print(f"[skip] missing {rel}")
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    changed = False
    for k, v in list(data.items()):
        if isinstance(v, str):
            new_v = v.replace("Obtainium", APP_NAME)
            if k == "obtainiumExportHyphenatedLowercase":
                new_v = "carl-hub-export"
            if new_v != v:
                data[k] = new_v
                changed = True
    if changed:
        path.write_text(json.dumps(data, indent=4, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(f"[ok]   updated {rel}")
    else:
        print(f"[same] {rel}")


def main() -> int:
    rebrand_android()
    generate_mipmaps()
    rebrand_dart()
    rebrand_translations()
    print("Carl Hub rebrand complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
