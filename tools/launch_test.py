#!/usr/bin/env python3
"""
Optional launch test: starts the Fabric client (Knot) in an isolated game directory
with only MaLiLib + BotBan installed, and verifies that the mixins are applied.

The mod's self-test hook (-Dbotban.selfTest=true) loads the three mixin target
classes right after mod initialization, which forces the Mixin transformation and
therefore proves the injection points resolve. The game may keep running to the
main menu or crash on rendering afterwards - only the mixin lines matter here.

Usage:
    python launch_test.py 26.3
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import (  # noqa: E402
    BUILD_DIR, MC_DIR, MOD_VERSION, ROOT, TARGETS, fail, find_malilib,
    find_version_dir, library_classpath,
)

TIMEOUT_SECONDS = 180

SUCCESS_MARKERS = [
    "[BotBan] self-test: loaded net.minecraft.client.gui.components.PlayerTabOverlay",
    "[BotBan] self-test: loaded net.minecraft.client.gui.spectator.PlayerMenuItem",
    "[BotBan] self-test: loaded net.minecraft.client.gui.spectator.categories.TeleportToPlayerMenuCategory",
]
FAILURE_PATTERNS = [
    "self-test: FAILED",
    "MixinApplyError",
    "Mixin apply failed",
    "InjectionError",
    "org.spongepowered.asm.mixin.throwables",
]


def main() -> None:
    # The console code page here is GBK; never let a stray replacement char break the run
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    argv = sys.argv[1:]

    def take_option(name: str) -> str | None:
        if name not in argv:
            return None
        index = argv.index(name)
        if index + 1 >= len(argv):
            fail(f"{name} needs a value")
        value = argv[index + 1]
        del argv[index:index + 2]
        return value

    loader_override = take_option("--loader")
    malilib_override = take_option("--malilib")
    positional = [a for a in argv if not a.startswith("-")]

    mc_version = positional[0] if positional else "26.3"
    if mc_version not in TARGETS:
        fail(f"unknown version {mc_version}")

    version_dir = find_version_dir(mc_version)
    client_jar = version_dir / f"{version_dir.name}.jar"
    version_json = version_dir / f"{version_dir.name}.json"
    malilib = Path(malilib_override) if malilib_override else find_malilib(version_dir, mc_version)
    if not malilib.is_file():
        fail(f"MaLiLib jar not found: {malilib}")
    mod_jar = BUILD_DIR / mc_version / f"botban-{MOD_VERSION}-fabric-{mc_version}.jar"

    if not mod_jar.is_file():
        fail(f"mod jar not built: {mod_jar}")

    suffix = f"-loader{loader_override}" if loader_override else ""
    run_dir = ROOT / "run" / f"test-{mc_version}{suffix}"
    mods_dir = run_dir / "mods"
    if run_dir.exists():
        shutil.rmtree(run_dir)
    mods_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(malilib, mods_dir / malilib.name)
    shutil.copyfile(mod_jar, mods_dir / mod_jar.name)

    natives = version_dir / "natives-windows-x86_64"
    # Native libs are extracted/loaded from a writable location inside the sandbox
    natives_copy = run_dir / "natives"
    shutil.copytree(natives, natives_copy, dirs_exist_ok=True)
    tmp_dir = run_dir / "tmp"
    for sub in ("jna", "lwjgl", "netty"):
        (tmp_dir / sub).mkdir(parents=True, exist_ok=True)

    cp = library_classpath(MC_DIR, version_json, loader_override) + [client_jar, malilib, mod_jar]

    version_data = __import__("json").loads(version_json.read_text(encoding="utf-8"))
    assets_index = version_data.get("assetIndex", {}).get("id", "34")
    log_path = run_dir / "launch.log"

    java = shutil.which("java")
    if not java:
        fail("java not found on PATH")

    cmd = [
        java,
        "-Xmx2G",
        "-Djava.io.tmpdir=" + str(tmp_dir),
        "-Djava.library.path=" + str(natives_copy / "java"),
        "-Djna.tmpdir=" + str(tmp_dir / "jna"),
        "-Dorg.lwjgl.system.SharedLibraryExtractPath=" + str(tmp_dir / "lwjgl"),
        "-Dio.netty.native.workdir=" + str(tmp_dir / "netty"),
        "-DFabricMcEmu=net.minecraft.client.main.Main",
        "--enable-native-access=ALL-UNNAMED",
        "--add-exports", "java.base/jdk.internal.misc=ALL-UNNAMED",
        "-Dmixin.debug.verbose=true",
        "-Dmixin.debug.export=true",
        "-Dbotban.selfTest=true",
        "-Dfabric.log.level=info",
        "-cp", os.pathsep.join(str(p) for p in cp),
        "net.fabricmc.loader.impl.launch.knot.KnotClient",
        "--username", "Dev",
        "--version", mc_version,
        "--gameDir", str(run_dir),
        "--assetsDir", str(MC_DIR / "assets"),
        "--assetIndex", assets_index,
        "--uuid", "00000000000000000000000000000000",
        "--accessToken", "0",
        "--clientId", "0",
        "--xuid", "0",
        "--versionType", "release",
    ]

    print(f"launching {mc_version} in {run_dir} ...")
    with open(log_path, "w", encoding="utf-8", errors="replace") as log:
        proc = subprocess.Popen(cmd, cwd=run_dir, stdout=log, stderr=subprocess.STDOUT)

        deadline = time.time() + TIMEOUT_SECONDS
        content = ""
        verdict = None

        while time.time() < deadline:
            time.sleep(1.0)
            try:
                content = log_path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue

            if any(p in content for p in FAILURE_PATTERNS):
                verdict = "FAILURE"
                break
            if all(m in content for m in SUCCESS_MARKERS):
                verdict = "SUCCESS"
                break
            if proc.poll() is not None:
                time.sleep(0.5)
                content = log_path.read_text(encoding="utf-8", errors="replace")
                verdict = "PROCESS_EXITED"
                break

        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()

    lines = content.splitlines()

    print("\n--- mixin / botban lines ---")
    for line in lines:
        if re.search(r"(Mixin|Mixing|botban|BotBan|ERROR|Exception|Caused by)", line, re.IGNORECASE):
            print(line[:400])

    print("\n--- result ---")
    if verdict == "SUCCESS":
        print("MIXIN SELF-TEST PASSED: all three target classes loaded")
        sys.exit(0)

    print(f"MIXIN SELF-TEST {verdict}")
    print(f"full log: {log_path}")
    sys.exit(1)


if __name__ == "__main__":
    main()
