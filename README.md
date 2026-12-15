# KOF â€™98 Wide Â· Android ARM64

An unofficial, AI-assisted Android port built on the KOF â€™98 and Neo Geo static recompilation projects. Tested on a Retroid Pocket 6. Version 1.2 runs offline.

**Build locally with your own game files.** This project provides patches, Android source and build tools. It ships no playable APK, ROM, BIOS, soundtrack, generated game code or signing key. Keep your personal build private.

## What changes in widescreen?

| Arcade Â· 4:3 | Wide Â· 16:9 |
| --- | --- |
| ![Arcade capture](arcade.png) | ![Wide capture](wide.png) |
| 320 Ã— 224 Â· 256 px separation | 400 Ã— 224 Â· 336 px separation |

The two screenshots show the same scripted duel. Each fighter gets 40 more pixels on their side. The portraits and gauges move out, while the timer stays centred. Corner routes and spacing can change. Pick 4:3 for the original playfield.

## Play and practice

- Arcade, two local controllers, training with health and meter refills, stage selection, EX variants and Omega Rugal.
- Hitbox display, input-based startup estimate, active frames, combo counter and single-frame advance. Special throw ranges are incomplete.
- Three save slots and one input replay per mode, aspect ratio and sound source. Record again to replace that replay.
- Pixels, scanlines, CRT grid and xBRZ 2Ã—. The app requests 120 Hz where available and targets the original simulation cadence of about 59.19 Hz.
- Later controller polling and smaller audio buffers target lower input lag. We have not measured button-to-photon latency.
- MVS sound or optional music from your own matching Neo Geo CD image. CD mode keeps arcade voices and effects.

![Omega Rugal in training](training.png)

The launcher is currently in French. Use X/Y to change options, Select or L1 for credit, Start to play, R1 for pause and L3 to advance one frame. Use R1 and **Reprendre** to resume. Two-controller play still needs wider device testing.

## Windows build

Use a fresh, short, private working directory **outside** this repository. Open an x64 Visual Studio 2022 developer prompt. Install C++ Build Tools, CMake 3.21+, Ninja, Git, Python 3.12 and JDK 21. Put their command-line tools on PATH. Set ANDROID_HOME to an Android SDK containing platform 36, Build Tools 35.0.0 and NDK 28.2.13676358. The target is Android 11+ arm64-v8a.

1. Supply your own MVS kof98.zip and neogeo.zip in the input folder. [checks.json](checks.json) lists the required members and SHA-256 values. A merged archive is OK. AES alone is insufficient.
2. Run one of the commands below from the checkout. The build downloads pinned source dependencies, compiles Windows helper programs and generates private code locally. Use a new work path for every fresh build. Allow several GB of temporary space.
3. The script signs a personal debug build at WORK/apk/KOF98-RP6-1.2.apk. It does not install it or upload anything. The local debug key uses the conventional public debug password. Keep the key and entire work tree private. A different signing key cannot update an existing installation in place.

### Arcade audio

~~~bat
python build.py D:\K98-input --work D:\K98-build
~~~

### Optional CD audio

Use a matching Japanese Neo Geo CD CHD v5, one data track and 39 audio tracks. The track parser is specific to this disc layout. Use trusted local files. Install FFmpeg on PATH and add these Python packages first.

~~~bat
python -m pip install numpy soundfile
python build.py D:\K98-input --cd D:\K98-input\disc.chd --work D:\K98-cd
~~~

## Reporting issues

Use [this checklist](BUG_REPORT.md) when opening a GitHub issue.

## Verification

The [device log](verification.txt) covers two 9,000-frame scripts on the original private 1.2 build. The 4:3 run checked 6,270,761 blocks and the wide training run checked 6,434,138. Both reported zero 68000 mismatches against Musashi and zero interpreted instructions in those runs. Profiling on a different build may yield different coverage. The fallback interpreter remains available. The Z80 and YM2610 are still modelled.

The comparison checks the recompiled program against the interpreter for the same mode. It cannot certify every matchup, physical input latency or parity with an arcade cabinet. For a useful bug report, include your device, Android version, mode, stage, characters, input sequence and expected result. Please keep ROMs, private logs, save files, music and APKs out of issues.

## Roadmap

**Rollback netcode and local Wi-Fi multiplayer are in development.** Two local test processes reached the same final RAM hash after 3,300 frames in an early experiment. Physical two-device testing is still pending. Version 1.2 includes neither networking feature. No release date yet.

Next tests include corner combos, wall carries, input latency and controller compatibility. See [the test plan](ROADMAP.md).

## Credits and terms

Built with Codex assistance. Thanks to [danilopaulinodasilva](https://github.com/danilopaulinodasilva/kof98recomp) for the widescreen base, [sp00nznet and contributors](https://github.com/sp00nznet/neogeorecomp) for the toolkit, and [omegakatana92](https://github.com/omegakatana92/The-King-of-Fighters-98-Recomp) for the MVS work. We also used SDL2, Musashi, ymfm, superzazu/z80, xBRZ, libchdr, stb_vorbis and the [FBNeo training scripts](https://github.com/peon2/fbneo-training-mode) as a reference for memory addresses.

Read the [MVS notice](NOTICE-mvs-LICENSE-STATUS.md.txt) and the other NOTICE files before use. The MVS project includes PolyForm Noncommercial terms. xBRZ has separate GPL terms. No blanket redistribution licence is granted for a combined game build. SNK owns the game and its trademarks. This fan project has no affiliation with SNK.
