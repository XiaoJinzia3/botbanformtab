#!/usr/bin/env python3
"""
Offline build script for BotBan (MaLiLib add-on).

Minecraft 26.x is published unobfuscated (no client_mappings in the version JSON),
so no remapping / Fabric Loom is needed: the mod is compiled directly against the
official client jar plus the installed MaLiLib jar and packaged with `jar`.

Usage:
    python build.py            # build both 26.2 and 26.3
    python build.py 26.2       # build a single version
    python build.py --clean    # remove build outputs first

Environment:
    BOTBAN_MC_DIR   Minecraft directory (default: D:\\MC\\.minecraft)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_VERSION = "1.0.0"
MC_DIR = Path(os.environ.get("BOTBAN_MC_DIR", r"D:\MC\.minecraft"))
BUILD_DIR = ROOT / "build"

TARGETS = {
    "26.2": {
        "minecraft_range": ">=26.2 <26.3",
        "malilib_range": ">=0.29.3-",
        "fabricloader_range": ">=0.19.3",
    },
    "26.3": {
        "minecraft_range": ">=26.3 <26.4",
        "malilib_range": ">=0.30.2-",
        "fabricloader_range": ">=0.20.1",
    },
}

# Optional compile-time overrides, used to prove compatibility with the oldest
# supported dependency versions (see --malilib / --loader).
MALILIB_OVERRIDE: Path | None = None
LOADER_OVERRIDE: str | None = None

# Mixin build bundled with a given Fabric Loader release (only needed for the
# oldest-loader compatibility build).
LOADER_MIXIN_VERSIONS = {
    "0.19.3": "0.17.3+mixin.0.8.7",
}


def fail(msg: str) -> None:
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def loader_key(name: str) -> tuple:
    """Sort key for version dir names like '26.2-Fabric 0.20.1'."""
    tail = name.split(" ", 1)[-1] if " " in name else "0"
    parts = []
    for chunk in tail.replace("+", ".").replace("-", ".").split("."):
        try:
            parts.append(int(chunk))
        except ValueError:
            parts.append(0)
    return tuple(parts)


def find_version_dir(mc_version: str) -> Path:
    versions = MC_DIR / "versions"
    if not versions.is_dir():
        fail(f"no versions directory at {versions}")

    candidates = [
        p for p in versions.iterdir()
        if p.is_dir() and p.name.startswith(mc_version + "-Fabric") and (p / f"{p.name}.jar").is_file()
    ]
    if not candidates:
        fail(f"no Fabric profile for Minecraft {mc_version} in {versions}")
    return max(candidates, key=lambda p: loader_key(p.name))


def find_malilib(version_dir: Path, mc_version: str) -> Path:
    mods = version_dir / "mods"
    jars = sorted(mods.glob(f"malilib-fabric-{mc_version}-*.jar"))
    if not jars:
        fail(f"no MaLiLib jar for {mc_version} in {mods}")
    return jars[-1]


def artifact_path_from_name(name: str) -> str | None:
    """group:artifact:version[:classifier] -> relative Maven path."""
    parts = name.split(":")
    if len(parts) < 3:
        return None
    group, artifact, version = parts[0], parts[1], parts[2]
    if len(parts) > 3:
        file_name = f"{artifact}-{version}-{parts[3]}.jar"
    else:
        file_name = f"{artifact}-{version}.jar"
    return "/".join(group.split(".") + [artifact, version, file_name])


def library_classpath(mc_dir: Path, version_json: Path, loader_version: str | None = None) -> list[Path]:
    data = json.loads(version_json.read_text(encoding="utf-8"))
    jars: list[Path] = []
    for lib in data.get("libraries", []):
        name = lib.get("name", "")

        # Allows compiling against the oldest supported Fabric Loader (e.g. 0.19.3),
        # together with the Mixin build that Loader ships with.
        if loader_version:
            if name.startswith("net.fabricmc:fabric-loader:"):
                jar = mc_dir / "libraries" / "net" / "fabricmc" / "fabric-loader" / loader_version / f"fabric-loader-{loader_version}.jar"
                if jar.is_file():
                    jars.append(jar)
                    continue
                print(f"  WARN missing loader jar: {jar}")
            if name.startswith("net.fabricmc:sponge-mixin:"):
                mixin_version = LOADER_MIXIN_VERSIONS.get(loader_version)
                if mixin_version:
                    jar = mc_dir / "libraries" / "net" / "fabricmc" / "sponge-mixin" / mixin_version / f"sponge-mixin-{mixin_version}.jar"
                    if jar.is_file():
                        jars.append(jar)
                        continue
                    print(f"  WARN missing mixin jar: {jar}")

        artifact = (lib.get("downloads") or {}).get("artifact") or {}
        rel = artifact.get("path") or artifact_path_from_name(name)
        if not rel:
            continue
        jar = mc_dir / "libraries" / rel
        if jar.is_file():
            jars.append(jar)
        elif "fabric" in name:
            print(f"  WARN missing library: {jar}")
    return jars


def copy_resources(dest: Path, mc_version: str) -> None:
    src_root = ROOT / "src" / "main" / "resources"
    values = {
        "${version}": MOD_VERSION,
        "${minecraft_range}": TARGETS[mc_version]["minecraft_range"],
        "${malilib_range}": TARGETS[mc_version]["malilib_range"],
        "${fabricloader_range}": TARGETS[mc_version]["fabricloader_range"],
    }

    for src in src_root.rglob("*"):
        if not src.is_file():
            continue
        rel = src.relative_to(src_root)
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)

        if src.name == "fabric.mod.json":
            text = src.read_text(encoding="utf-8")
            for key, value in values.items():
                text = text.replace(key, value)
            # Validate the result so a broken placeholder cannot slip into the jar
            json.loads(text)
            out.write_text(text, encoding="utf-8", newline="\n")
        else:
            shutil.copyfile(src, out)


def build_version(mc_version: str) -> Path:
    version_dir = find_version_dir(mc_version)
    client_jar = version_dir / f"{version_dir.name}.jar"
    version_json = version_dir / f"{version_dir.name}.json"
    use_override = mc_version == "26.2"
    malilib_jar = MALILIB_OVERRIDE if (use_override and MALILIB_OVERRIDE) else find_malilib(version_dir, mc_version)
    loader_override = LOADER_OVERRIDE if use_override else None

    print(f"\n=== BotBan {MOD_VERSION} for Minecraft {mc_version} ===")
    print(f"  profile : {version_dir}")
    print(f"  client  : {client_jar.name}")
    print(f"  malilib : {malilib_jar.name}")
    if loader_override:
        print(f"  loader  : {loader_override} (compat build)")
    if MALILIB_OVERRIDE and use_override:
        print(f"  malilib override: {MALILIB_OVERRIDE}")

    libs = library_classpath(MC_DIR, version_json, loader_override)
    if not libs:
        fail("could not resolve any Minecraft libraries")

    cp = libs + [client_jar, malilib_jar]
    missing = [str(p) for p in cp if not p.is_file()]
    if missing:
        fail("missing classpath entries:\n  " + "\n  ".join(missing))

    out_dir = BUILD_DIR / mc_version
    classes = out_dir / "classes"
    if classes.exists():
        shutil.rmtree(classes)
    classes.mkdir(parents=True, exist_ok=True)

    sources = sorted(str(p) for p in (ROOT / "src" / "main" / "java").rglob("*.java"))
    if not sources:
        fail("no Java sources found")

    java_home = os.environ.get("JAVA_HOME")
    javac = str(Path(java_home) / "bin" / "javac.exe") if java_home else "javac"
    jar_tool = str(Path(java_home) / "bin" / "jar.exe") if java_home else "jar"

    cmd = [
        javac,
        "--release", "25",
        "-encoding", "UTF-8",
        "-proc:none",
        "-nowarn",
        "-Xlint:-options",
        "-classpath", os.pathsep.join(str(p) for p in cp),
        "-d", str(classes),
    ] + sources

    print(f"  compiling {len(sources)} source files against {len(cp)} classpath entries ...")
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode != 0:
        fail(f"javac failed with exit code {result.returncode}")

    copy_resources(classes, mc_version)

    jar_path = out_dir / f"botban-{MOD_VERSION}-fabric-{mc_version}.jar"
    if jar_path.exists():
        jar_path.unlink()

    result = subprocess.run([jar_tool, "--create", "--file", str(jar_path), "-C", str(classes), "."], cwd=ROOT)
    if result.returncode != 0 or not jar_path.is_file():
        fail(f"jar packaging failed with exit code {result.returncode}")

    print(f"  built   : {jar_path} ({jar_path.stat().st_size} bytes)")
    return jar_path


def main() -> None:
    global MALILIB_OVERRIDE, LOADER_OVERRIDE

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

    malilib_opt = take_option("--malilib")
    loader_opt = take_option("--loader")
    if malilib_opt:
        MALILIB_OVERRIDE = Path(malilib_opt)
        if not MALILIB_OVERRIDE.is_file():
            fail(f"--malilib jar not found: {MALILIB_OVERRIDE}")
    if loader_opt:
        LOADER_OVERRIDE = loader_opt

    args = [a for a in argv if not a.startswith("-")]
    if "--clean" in argv and BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
        print(f"cleaned {BUILD_DIR}")

    if not args:
        versions = list(TARGETS)
    else:
        versions = []
        for arg in args:
            key = arg.replace("mc", "").replace("v", "")
            if key not in TARGETS:
                fail(f"unknown Minecraft version '{arg}' (known: {', '.join(TARGETS)})")
            versions.append(key)

    built = [build_version(v) for v in versions]
    print("\n=== done ===")
    for path in built:
        print("  " + str(path))


if __name__ == "__main__":
    main()
