#!/usr/bin/env python3
"""Rename the AndroidComposeBase starter for a new application.

Run from any directory. This script intentionally refuses already initialized or
unrecognized checkouts so a partial replacement cannot look like success.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

SOURCE_NAME = "AndroidComposeBase"
SOURCE_APP_PACKAGE = "com.thanhng224.androidcomposebase"
SOURCE_CORE_PACKAGE = f"{SOURCE_APP_PACKAGE}.core"
SOURCE_PLUGIN_PACKAGE = "androidcomposebase.buildlogic"
METADATA_LOGGER_MARKERS = (
    "internal class MetadataLoggingInterceptor(",
    'const val TAG = "NetworkMetadata"',
    "Log.d(TAG, it)",
)
IGNORED_PARTS = {
    ".git", ".gradle", ".idea", ".kotlin", "build", "generated", "intermediates",
    "outputs", "reports", "test-results", "__pycache__",
}
IGNORED_SUFFIXES = {".aar", ".bin", ".class", ".ico", ".jar", ".jpg", ".jpeg", ".png", ".pyc", ".so", ".webp"}
# String resources that are sample-only despite not living under the demo_/design_system_
# prefixes cleaned wholesale below; kept as one set so the removal pass and its post-check
# agree on what "clean" means.
SAMPLE_ONLY_STRING_NAMES = frozenset({"navigation_demo", "navigation_design"})


class InitError(RuntimeError):
    """Expected validation or transformation failure."""


def valid_project_name(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Z][A-Za-z0-9_]*", value))


def valid_package(value: str) -> bool:
    if not re.fullmatch(r"[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)+", value):
        return False
    keywords = {
        "abstract", "as", "assert", "boolean", "break", "byte", "case", "catch", "char",
        "class", "const", "continue", "default", "do", "double", "else", "enum", "extends",
        "false", "final", "finally", "float", "for", "fun", "goto", "if", "implements", "in",
        "instanceof", "int", "interface", "is", "long", "native", "new", "null", "object",
        "package", "private", "protected", "public", "return", "short", "static", "super",
        "switch", "synchronized", "this", "throw", "throws", "transient", "true", "try", "typealias",
        "typeof", "val", "var", "void", "volatile", "when", "while",
    }
    return not any(part in keywords or part == "_" for part in value.split("."))


def escape_android_string_resource(value: str) -> str:
    """Escape Android string syntax; ElementTree separately escapes XML markup."""
    escaped = value.replace("\\", "\\\\").replace("'", "\\'").replace('"', '\\"')
    if escaped.startswith(("@", "?")):
        escaped = "\\" + escaped
    return escaped


def _is_ignored(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    if relative.parts[:2] == ("docs", "archive"):
        return True
    if set(relative.parts) & IGNORED_PARTS or path.suffix.lower() in IGNORED_SUFFIXES:
        return True
    return any(part.startswith(".") and part != ".github" for part in relative.parts[:-1])


def _tracked_or_existing(root: Path, source: Path, destination: Path) -> None:
    if not source.exists():
        return
    if destination.exists() and source.resolve() != destination.resolve():
        raise InitError(f"Refusing to overwrite existing path: {destination.relative_to(root)}")


def _move(root: Path, source: Path, destination: Path, dry_run: bool) -> bool:
    if not source.exists() or source.resolve() == destination.resolve():
        return False
    _tracked_or_existing(root, source, destination)
    if dry_run:
        print(f"  move {source.relative_to(root)} -> {destination.relative_to(root)}")
        return True
    destination.parent.mkdir(parents=True, exist_ok=True)
    if (root / ".git").exists():
        try:
            subprocess.run(["git", "mv", str(source), str(destination)], cwd=root, check=True, capture_output=True)
            return True
        except (OSError, subprocess.CalledProcessError):
            pass
    if destination.exists():
        raise InitError(f"Destination appeared during move: {destination.relative_to(root)}")
    shutil.move(str(source), str(destination))
    return True


def _source_markers(root: Path) -> list[Path]:
    return [
        root / "settings.gradle.kts",
        root / "app/build.gradle.kts",
        root / "app/src/main/AndroidManifest.xml",
        root / "app/src/main/java/com/thanhng224/androidcomposebase/AndroidComposeBaseApplication.kt",
        root / "core/build.gradle.kts",
        root / "core/ui/build.gradle.kts",
        root / "core/api/core.api",
        root / "baselineprofile/src/main/java/com/thanhng224/androidcomposebase/baselineprofile/CriticalJourney.kt",
    ]


def validate_source(root: Path, scope: str) -> None:
    missing = [path.relative_to(root) for path in _source_markers(root) if not path.is_file()]
    if missing:
        raise InitError("Unrecognized AndroidComposeBase source; missing markers: " + ", ".join(map(str, missing)))
    settings = (root / "settings.gradle.kts").read_text(encoding="utf-8")
    app_build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
    if f'rootProject.name = "{SOURCE_NAME}"' not in settings:
        raise InitError("This checkout is already initialized or rootProject.name was changed.")
    if f'namespace = "{SOURCE_APP_PACKAGE}"' not in app_build:
        raise InitError("This checkout is already initialized or the app namespace marker is missing.")
    if scope == "full":
        core_build = (root / "core/build.gradle.kts").read_text(encoding="utf-8")
        if f'namespace = "{SOURCE_CORE_PACKAGE}"' not in core_build:
            raise InitError("Full scope requires the original core namespace marker.")


def _replacement_pairs(project_name: str, app_package: str, core_package: str, scope: str) -> list[tuple[str, str]]:
    pairs = [
        (SOURCE_APP_PACKAGE, app_package),
        (SOURCE_APP_PACKAGE.replace(".", "/"), app_package.replace(".", "/")),
        (f"L{SOURCE_APP_PACKAGE.replace('.', '/')}/", f"L{app_package.replace('.', '/')}/"),
        ("AndroidComposeBaseApplication", f"{project_name}Application"),
        (f'rootProject.name = "{SOURCE_NAME}"', f'rootProject.name = "{project_name}"'),
        (".AndroidComposeBaseApplication", f".{project_name}Application"),
    ]
    if scope == "full":
        plugin_prefix = re.sub(r"[^a-zA-Z0-9]", "", project_name).lower()
        pairs.extend([
            (SOURCE_CORE_PACKAGE, core_package),
            (SOURCE_CORE_PACKAGE.replace(".", "/"), core_package.replace(".", "/")),
            (f"L{SOURCE_CORE_PACKAGE.replace('.', '/')}/", f"L{core_package.replace('.', '/')}/"),
            (SOURCE_PLUGIN_PACKAGE, f"{plugin_prefix}.buildlogic"),
            ("androidcomposebase.", f"{plugin_prefix}."),
            ("# Android App Starter (Compose)", f"# {project_name}"),
            ("AndroidComposeBase", project_name),
            ("Widget.AndroidComposeBase", f"Widget.{project_name}"),
            ("TextAppearance.AndroidComposeBase", f"TextAppearance.{project_name}"),
            ('artifactId.set("AndroidComposeBase-ui")', f'artifactId.set("{project_name}-ui")'),
            ('displayName.set("AndroidComposeBase Core")', f'displayName.set("{project_name} Core")'),
            ('displayName.set("AndroidComposeBase UI")', f'displayName.set("{project_name} UI")'),
        ])
    return sorted(set(pairs), key=lambda item: len(item[0]), reverse=True)


def _package_moves(root: Path, module: Path, source_package: str, target_package: str, source_sets: Iterable[str]) -> list[tuple[Path, Path]]:
    source = Path(*source_package.split("."))
    target = Path(*target_package.split("."))
    if source == target:
        return []
    return [
        (root / module / "src" / source_set / "java" / source, root / module / "src" / source_set / "java" / target)
        for source_set in source_sets
    ]


def _planned_moves(root: Path, project_name: str, app_package: str, core_package: str, scope: str) -> list[tuple[Path, Path]]:
    old_app = root / "app/src/main/java" / Path(*SOURCE_APP_PACKAGE.split(".")) / "AndroidComposeBaseApplication.kt"
    new_app = root / "app/src/main/java" / Path(*SOURCE_APP_PACKAGE.split(".")) / f"{project_name}Application.kt"
    moves = [(old_app, new_app)]
    moves.extend(_package_moves(root, Path("app"), SOURCE_APP_PACKAGE, app_package, ("main", "test", "androidTest")))
    moves.extend(_package_moves(root, Path("baselineprofile"), f"{SOURCE_APP_PACKAGE}.baselineprofile", f"{app_package}.baselineprofile", ("main",)))
    if scope != "full":
        return moves

    moves.extend(_package_moves(root, Path("core"), SOURCE_CORE_PACKAGE, core_package, ("main", "test", "testFixtures", "androidTest")))
    moves.extend(_package_moves(root, Path("core/ui"), f"{SOURCE_CORE_PACKAGE}.ui", f"{core_package}.ui", ("main", "test", "androidTest")))

    plugin_prefix = re.sub(r"[^a-zA-Z0-9]", "", project_name).lower()
    moves.append((
        root / "build-logic/src/main/kotlin/androidcomposebase",
        root / "build-logic/src/main/kotlin" / plugin_prefix,
    ))
    for name in ("android-application", "android-library", "published-library", "quality"):
        moves.append((
            root / f"build-logic/src/main/kotlin/androidcomposebase.{name}.gradle.kts",
            root / f"build-logic/src/main/kotlin/{plugin_prefix}.{name}.gradle.kts",
        ))
    return moves


def _validate_planned_moves(root: Path, moves: Iterable[tuple[Path, Path]]) -> None:
    for source, destination in moves:
        if not source.exists() or source.resolve() == destination.resolve():
            continue
        if source.is_dir() and source.resolve() in destination.resolve().parents:
            raise InitError(f"Refusing to move a directory into itself: {source.relative_to(root)} -> {destination.relative_to(root)}")
        _tracked_or_existing(root, source, destination)


def _move_source_tree(root: Path, project_name: str, app_package: str, core_package: str, scope: str, dry_run: bool) -> int:
    moves = _planned_moves(root, project_name, app_package, core_package, scope)
    _validate_planned_moves(root, moves)
    return sum(_move(root, source, destination, dry_run) for source, destination in moves)


def _replace_app_name(root: Path, app_name: str, dry_run: bool) -> int:
    count = 0
    for path in (root / "app/src/main/res/values/strings.xml", root / "app/src/main/res/values-vi/strings.xml"):
        if not path.exists():
            continue
        tree = ET.parse(path)
        node = tree.getroot().find("string[@name='app_name']")
        if node is None:
            raise InitError(f"Missing app_name resource in {path.relative_to(root)}")
        node.text = escape_android_string_resource(app_name)
        if dry_run:
            print(f"  update {path.relative_to(root)} app_name")
        else:
            tree.write(path, encoding="utf-8", xml_declaration=True)
        count += 1
    return count


def _validate_app_name_resources(root: Path) -> None:
    for path in (root / "app/src/main/res/values/strings.xml", root / "app/src/main/res/values-vi/strings.xml"):
        if not path.is_file():
            raise InitError(f"Missing app name resources: {path.relative_to(root)}")
        tree = ET.parse(path)
        if tree.getroot().find("string[@name='app_name']") is None:
            raise InitError(f"Missing app_name resource in {path.relative_to(root)}")


def _replace_text(root: Path, pairs: list[tuple[str, str]], dry_run: bool, scope: str) -> int:
    changed = 0
    ignored_files = {"init_project.py", "test_init_project.py", "smoke_init_project.py"}
    for directory, _, filenames in os.walk(root):
        for filename in filenames:
            path = Path(directory) / filename
            if filename in ignored_files or _is_ignored(path, root):
                continue
            try:
                original = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            updated = original
            protected_core: list[tuple[str, str]] = []
            if scope == "app-only":
                for index, marker in enumerate((SOURCE_CORE_PACKAGE, SOURCE_CORE_PACKAGE.replace(".", "/"), f"L{SOURCE_CORE_PACKAGE.replace('.', '/')}/")):
                    sentinel = f"__ANDROIDCOMPOSEBASE_CORE_{index}__"
                    if marker in updated:
                        updated = updated.replace(marker, sentinel)
                        protected_core.append((sentinel, marker))
            for source, destination in pairs:
                updated = updated.replace(source, destination)
            for sentinel, marker in protected_core:
                updated = updated.replace(sentinel, marker)
            if updated == original:
                continue
            changed += 1
            if dry_run:
                print(f"  update {path.relative_to(root)}")
            else:
                path.write_text(updated, encoding="utf-8")
    return changed


def _remove_tree(root: Path, path: Path, dry_run: bool) -> int:
    if not path.exists():
        return 0
    if dry_run:
        print(f"  remove {path.relative_to(root)}")
    elif path.is_dir():
        shutil.rmtree(path)
    else:
        path.unlink()
    return 1


def _clean_sample_route_sources(root: Path, app_package: str) -> tuple[Path, str]:
    """Returns MainShell.kt and its source with every reference to the `sample` package removed."""
    target_dir = root / "app/src/main/java" / Path(*app_package.split("."))
    package_dir = target_dir if target_dir.exists() else root / "app/src/main/java" / Path(*SOURCE_APP_PACKAGE.split("."))
    source_app_package = app_package if target_dir.exists() else SOURCE_APP_PACKAGE
    main_shell = package_dir / "presentation/MainShell.kt"
    if not main_shell.is_file():
        raise InitError(f"Cannot clean sample routes: missing {main_shell.relative_to(root)}")
    source = main_shell.read_text(encoding="utf-8")
    # Each marker is a whole line: the two imports of sample/SampleNavigation.kt, the tab list
    # entry, and the entry-provider registration.
    markers = (
        f"import {source_app_package}.sample.sampleEntries\n",
        f"import {source_app_package}.sample.sampleTopLevelDestinations\n",
        "        addAll(sampleTopLevelDestinations)\n",
        "                sampleEntries()\n",
    )
    missing = [marker for marker in markers if source.count(marker) != 1]
    if missing:
        raise InitError("MainShell sample markers changed; refusing partial cleanup: " + ", ".join(marker.strip() for marker in missing))
    for marker in markers:
        source = source.replace(marker, "")
    if f"{source_app_package}.sample." in source or "sampleEntries" in source or "sampleTopLevelDestinations" in source:
        raise InitError("Sample navigation references remain after cleanup.")
    return main_shell, source


def _remove_sample_routes(root: Path, app_package: str, dry_run: bool) -> int:
    main_shell, source = _clean_sample_route_sources(root, app_package)
    changed = source != main_shell.read_text(encoding="utf-8")
    if dry_run:
        if changed:
            print("  clean sample routes in MainShell.kt")
    else:
        main_shell.write_text(source, encoding="utf-8")
    return int(changed)


def _find_block_span(source: str, marker: str, opening: str, closing: str) -> tuple[int, int]:
    """Returns the (start, end) span of the balanced `opening`/`closing` block that follows `marker`.

    `start` is the index of `marker` itself; `end` is exclusive and points just past the
    matching `closing` character, before any trailing whitespace/newline.
    """
    start_at = source.find(marker)
    if start_at < 0:
        raise InitError(f"Missing Kotlin sample marker: {marker.strip()}")
    delimiter_at = source.find(opening, start_at)
    if delimiter_at < 0:
        raise InitError(f"Missing Kotlin sample block delimiter after: {marker.strip()}")
    depth = 0
    in_string = False
    escaped = False
    index = delimiter_at
    while index < len(source):
        character = source[index]
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
        elif character == '"':
            in_string = True
        elif character == opening:
            depth += 1
        elif character == closing:
            depth -= 1
            if depth == 0:
                return start_at, index + 1
        index += 1
    raise InitError(f"Unclosed Kotlin sample block: {marker.strip()}")


def _remove_delimited(source: str, marker: str, opening: str, closing: str) -> str:
    start_at, end_at = _find_block_span(source, marker, opening, closing)
    while end_at < len(source) and source[end_at] in " \t":
        end_at += 1
    if end_at < len(source) and source[end_at] == "\n":
        end_at += 1
    return source[:start_at] + source[end_at:]


def _remove_kotlin_call(source: str, marker: str) -> str:
    return _remove_delimited(source, marker, "(", ")")


def _remove_sample_kover_includes(source: str, marker: str) -> str:
    """Strips only the `*.sample.*` include lines out of the Kover block that follows `marker`.

    Unlike removing the whole block, this keeps the rest of it (real-feature includes,
    excludes, and any `verify` rule) intact, so an initialized app keeps its coverage gate.
    """
    start_at, end_at = _find_block_span(source, marker, "{", "}")
    block = source[start_at:end_at]
    kept_lines = [line for line in block.splitlines(keepends=True) if not re.search(r'"[^"]*\.sample\.[^"]*"', line)]
    new_block = "".join(kept_lines)
    if new_block == block:
        raise Ini…3054 tokens truncated…c/release/generated/baselineProfiles/baseline-prof.txt",
        )
        leftovers = [path.relative_to(root) for path in markers if path.exists()]
        main_shell = (package_dir / "presentation/MainShell.kt").read_text(encoding="utf-8")
        app_build = (root / "app/build.gradle.kts").read_text(encoding="utf-8")
        manifest = (root / "app/src/main/AndroidManifest.xml").read_text(encoding="utf-8")
        if f"{app_package}.sample." in main_shell or "sampleEntries" in main_shell or "sampleTopLevelDestinations" in main_shell:
            leftovers.append(Path("app/src/main/java") / Path(*app_package.split(".")) / "presentation/MainShell.kt")
        if any(marker in app_build for marker in ("libs.room.", "libs.retrofit.", "libs.okhttp.", "API_BASE_URL", "sample.demo", "sample.designsystem")):
            leftovers.append(Path("app/build.gradle.kts"))
        if "android.permission.INTERNET" in manifest:
            leftovers.append(Path("app/src/main/AndroidManifest.xml"))
        for relative in ("app/src/main/res/values/strings.xml", "app/src/main/res/values-vi/strings.xml"):
            resources = ET.parse(root / relative).getroot()
            stale_strings = [
                node.attrib.get("name", "")
                for node in resources
                if node.attrib.get("name", "").startswith(("demo_", "design_system_"))
                or node.attrib.get("name") in SAMPLE_ONLY_STRING_NAMES
            ]
            if stale_strings:
                leftovers.append(Path(relative))
        if leftovers:
            raise InitError("Post-check failed: cleaned sample remnants: " + ", ".join(map(str, leftovers)))


def _find_marker(root: Path, marker: str) -> bool:
    for directory, _, filenames in os.walk(root):
        for filename in filenames:
            path = Path(directory) / filename
            if filename in {"init_project.py", "test_init_project.py", "smoke_init_project.py"} or _is_ignored(path, root):
                continue
            try:
                if marker in path.read_text(encoding="utf-8"):
                    return True
            except (UnicodeDecodeError, OSError):
                continue
    return False


def _rename_plugin_files(root: Path, project_name: str, dry_run: bool) -> int:
    count = 0
    prefix = re.sub(r"[^a-zA-Z0-9]", "", project_name).lower()
    for name in ("android-application", "android-library", "published-library", "quality"):
        source = root / f"build-logic/src/main/kotlin/androidcomposebase.{name}.gradle.kts"
        destination = root / f"build-logic/src/main/kotlin/{prefix}.{name}.gradle.kts"
        count += _move(root, source, destination, dry_run)
    return count


def run(root: Path, project_name: str, app_name: str, app_package: str, core_package: str, scope: str, clean: bool, dry_run: bool, force: bool, skip_build_check: bool) -> int:
    if scope not in {"full", "app-only"}:
        raise InitError("Scope must be 'full' or 'app-only'.")
    if not valid_project_name(project_name):
        raise InitError("Project name must be PascalCase and contain only letters, digits, and underscores.")
    if not valid_package(app_package) or not valid_package(core_package):
        raise InitError("Application and core packages must be valid lowercase Kotlin package names.")
    if not app_name.strip():
        raise InitError("App display name must not be empty.")
    if scope == "full" and app_package == core_package:
        raise InitError("Application and core packages must be different.")
    validate_source(root, scope)
    _validate_app_name_resources(root)
    if clean:
        validate_clean_sample_source(root)
    if not dry_run and not force and (root / ".git").exists():
        status = subprocess.run(["git", "status", "--porcelain"], cwd=root, check=True, capture_output=True, text=True)
        if status.stdout.strip():
            raise InitError("Git working tree has changes. Commit/stash first or pass --force.")

    moves = _move_source_tree(root, project_name, app_package, core_package, scope, dry_run)
    changes = _replace_text(root, _replacement_pairs(project_name, app_package, core_package, scope), dry_run, scope)
    changes += _replace_app_name(root, app_name, dry_run)
    changes += _remove_tree(root, root / "app/src/release/generated/baselineProfiles/baseline-prof.txt", dry_run)
    if moves + changes == 0:
        raise InitError("No source markers were changed; refusing to report initialization success.")
    if clean:
        clean_samples(root, app_package, dry_run)
    if dry_run:
        print("Dry run complete; no files were changed.")
        return moves + changes

    _verify(root, app_package, core_package, scope, clean)
    if not skip_build_check:
        gradlew = root / ("gradlew.bat" if os.name == "nt" else "gradlew")
        if not gradlew.exists():
            raise InitError("Gradle wrapper is missing; use --skip-build-check only if you will build separately.")
        tasks = [":app:assembleDebug"]
        if scope == "full":
            tasks.extend([":core:apiDump", ":core:ui:apiDump"])
        subprocess.run([str(gradlew), *tasks], cwd=root, check=True)
        subprocess.run([str(gradlew), "check"], cwd=root, check=True)
    return moves + changes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize AndroidComposeBase for a new application.")
    parser.add_argument("--project-name", required=True, help="PascalCase project name, for example AcmeShop")
    parser.add_argument("--app-name", help="Human-readable launcher name")
    parser.add_argument("--package", required=True, dest="app_package", help="Application package / application ID")
    parser.add_argument("--core-package", help="Core package in full scope (defaults to <package>.core)")
    parser.add_argument("--scope", choices=("full", "app-only"), default="full")
    parser.add_argument("--clean-samples", action="store_true", help="Remove the weather and design-system demos")
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing")
    parser.add_argument("--skip-build-check", action="store_true", help="Skip builds after the rename")
    parser.add_argument("--force", action="store_true", help="Allow initializing a dirty Git checkout")
    return parser.parse_args()


def configure_gitflow_for_new_project(root: Path) -> None:
    dependabot_file = root / ".github" / "dependabot.yml"
    if dependabot_file.exists():
        try:
            content = dependabot_file.read_text(encoding="utf-8")
            if "target-branch:" not in content:
                content = content.replace('directory: "/"\n', 'directory: "/"\n    target-branch: "develop"\n')
                dependabot_file.write_text(content, encoding="utf-8")
        except Exception:
            pass

    if (root / ".git").exists():
        try:
            branch_res = subprocess.run(["git", "branch", "--show-current"], cwd=root, capture_output=True, text=True)
            current_branch = branch_res.stdout.strip()
            if current_branch != "develop":
                check_res = subprocess.run(["git", "rev-parse", "--verify", "develop"], cwd=root, capture_output=True)
                if check_res.returncode == 0:
                    subprocess.run(["git", "checkout", "develop"], cwd=root, check=True, capture_output=True)
                else:
                    subprocess.run(["git", "checkout", "-b", "develop"], cwd=root, check=True, capture_output=True)
                print("GitFlow: Switched to branch 'develop'.")
        except Exception:
            pass


def main() -> int:
    args = parse_args()
    root = Path(__file__).resolve().parent.parent
    core_package = args.core_package or (f"{args.app_package}.core" if args.scope == "full" else SOURCE_CORE_PACKAGE)
    app_name = args.app_name or re.sub(r"([a-z])([A-Z])", r"\1 \2", args.project_name)
    try:
        changed = run(root, args.project_name, app_name, args.app_package, core_package, args.scope, args.clean_samples, args.dry_run, args.force, args.skip_build_check)
    except (InitError, OSError, subprocess.CalledProcessError, ET.ParseError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print(f"Initialized {args.project_name} ({args.scope}; clean_samples={args.clean_samples}) with {changed} source changes.")
    if not args.dry_run:
        configure_gitflow_for_new_project(root)
        print("Generate a fresh baseline profile after adding your app journeys: ./gradlew :app:generateBaselineProfile")
        print("Next steps:")
        print("  1. Review changes: git status && git diff")
        print("  2. Push branches to your new remote:")
        print("       git push -u origin main && git push -u origin develop")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
