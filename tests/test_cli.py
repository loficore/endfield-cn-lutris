from __future__ import annotations

import hashlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI = REPO_ROOT / "scripts" / "endfield-cn"


def load_cli_module():
    loader = importlib.machinery.SourceFileLoader("endfield_cn_cli", str(CLI))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules[loader.name] = module
    loader.exec_module(module)
    return module


CLI_MOD = load_cli_module()


def run_cli(args, *, home: Path, check: bool = False):
    env = os.environ.copy()
    env["HOME"] = str(home)
    env.pop("XDG_DATA_HOME", None)
    env.pop("XDG_CONFIG_HOME", None)
    env.pop("XDG_CACHE_HOME", None)
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        env=env,
        check=check,
    )


def make_fake_dwproton_tarball(path: Path, *, top_dir: str = "dwproton-test-x86_64") -> str:
    with tarfile.open(path, "w:xz") as tar:
        def add_bytes(name: str, data: bytes, mode: int = 0o644):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            info.mode = mode
            tar.addfile(info, io.BytesIO(data))

        add_bytes(f"{top_dir}/proton", b"#!/bin/sh\necho dwproton\n", 0o755)
        add_bytes(f"{top_dir}/files/bin/wine", b"#!/bin/sh\necho wine\n", 0o755)
        add_bytes(f"{top_dir}/version", b"dwproton-test\n")
    return hashlib.sha512(path.read_bytes()).hexdigest()


class RepoAssetsTests(unittest.TestCase):
    def test_versions_env(self):
        versions = CLI_MOD.load_versions()
        self.assertEqual(versions["DWPROTON_TESTED"], "dwproton-11.0-19")
        self.assertEqual(len(versions["DWPROTON_TESTED_SHA512"]), 128)
        self.assertRegex(versions["DWPROTON_TESTED_SHA512"], r"^[0-9a-f]{128}$")

    def test_base_installer_yaml(self):
        data = yaml.safe_load((REPO_ROOT / "installers" / "arknights-endfield-launcher-cn.yml").read_text(encoding="utf-8"))
        self.assertEqual(data["game_slug"], "arknights-endfield")
        self.assertEqual(data["slug"], "arknights-endfield-launcher-cn")
        self.assertEqual(data["runner"], "wine")
        script = data["script"]
        setup = script["files"][0]["setup"]
        self.assertIn("launcher.hypergryph.com", setup["url"])
        self.assertIn("ta=endfield", setup["url"])
        self.assertIn("channel=1&sub_channel=1", setup["url"])
        self.assertEqual(setup["referer"], "https://endfield.hypergryph.com/")
        self.assertEqual(script["game"]["exe"], "drive_c/Program Files/Hypergryph Launcher/Launcher.exe")
        self.assertEqual(script["game"]["prefix"], "$GAMEDIR")
        task_names = [task["task"]["name"] for task in script["installer"]]
        self.assertEqual(task_names, ["create_prefix", "winetricks", "wineexec"])

    def test_render_pinned_yaml(self):
        versions = CLI_MOD.load_versions()
        rendered = CLI_MOD.render_installer(versions["DWPROTON_TESTED"], versions["DWPROTON_TESTED_SHA512"])
        self.assertNotIn("{{", rendered)
        data = yaml.safe_load(rendered)
        self.assertEqual(data["script"]["wine"]["version"], "dwproton-11.0-19-x86_64")
        self.assertEqual(data["script"]["system"]["env"]["LANG"], "zh_CN.UTF-8")
        self.assertIn(versions["DWPROTON_TESTED_SHA512"], data["notes"])
        self.assertIn("Lutris runner 目录：dwproton-11.0-19-x86_64", data["notes"])

    def test_lutris_runner_name(self):
        self.assertEqual(CLI_MOD.lutris_runner_name("dwproton-11.0-19"), "dwproton-11.0-19-x86_64")
        self.assertEqual(CLI_MOD.lutris_runner_name("dwproton-11.0-19-x86_64"), "dwproton-11.0-19-x86_64")
        with self.assertRaises(CLI_MOD.CliError):
            CLI_MOD.lutris_runner_name("../evil")

    def test_cli_render_stdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_cli(["render", "--stdout"], home=Path(tmp))
            self.assertEqual(result.returncode, 0, result.stderr)
            data = yaml.safe_load(result.stdout)
            self.assertEqual(data["script"]["wine"]["version"], "dwproton-11.0-19-x86_64")


class HelperTests(unittest.TestCase):
    def test_parse_sha512(self):
        digest = "ab" * 64
        self.assertEqual(CLI_MOD.parse_sha512(f"{digest}  file.tar.xz\n"), digest)
        with self.assertRaises(CLI_MOD.CliError):
            CLI_MOD.parse_sha512("not a hash")

    def test_rewrite_asset_url(self):
        url = "https://github.com/dawn-winery/dwproton-mirror/releases/download/v/file.tar.xz"
        self.assertEqual(CLI_MOD.rewrite_asset_url(url, None), url)
        self.assertEqual(
            CLI_MOD.rewrite_asset_url(url, "https://mirror.example/"),
            "https://mirror.example/" + url,
        )
        self.assertEqual(
            CLI_MOD.rewrite_asset_url(url, "https://proxy.example/{url}"),
            "https://proxy.example/" + url,
        )
        with self.assertRaises(CLI_MOD.CliError):
            CLI_MOD.rewrite_asset_url(url, "mirror.example")

    def test_pick_release_assets(self):
        release = {
            "tag": "dwproton-11.0-19",
            "assets": {
                "dwproton-11.0-19-x86_64.tar.xz": {"url": "https://example/a.tar.xz", "size": 123},
                "dwproton-11.0-19-x86_64.sha512sum": {"url": "https://example/a.sha512sum", "size": 161},
                "dwproton-11.0-19-x86_64.tar.xz.torrent": {"url": "https://example/a.torrent", "size": 1},
            },
        }
        name, asset, checksum_name, checksum_asset = CLI_MOD.pick_release_assets(release)
        self.assertEqual(name, "dwproton-11.0-19-x86_64.tar.xz")
        self.assertEqual(asset["size"], 123)
        self.assertEqual(checksum_name, "dwproton-11.0-19-x86_64.sha512sum")
        self.assertEqual(checksum_asset["url"], "https://example/a.sha512sum")

    def test_install_runner_from_archive_flattens_top_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            archive = tmp_path / "dwproton-test.tar.xz"
            digest = make_fake_dwproton_tarball(archive)
            runner_dir = tmp_path / "runners" / "wine"
            dest = CLI_MOD.install_runner_from_archive(archive, runner_dir, "dwproton-test")
            self.assertEqual(dest, runner_dir / "dwproton-test-x86_64")
            self.assertTrue((dest / "proton").is_file())
            self.assertTrue((dest / "files" / "bin" / "wine").is_file())
            self.assertTrue(os.access(dest / "proton", os.X_OK))
            self.assertEqual(CLI_MOD.sha512_file(archive), digest)

    def test_install_runner_accepts_relative_internal_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            archive = tmp_path / "dwproton-symlink.tar.xz"
            with tarfile.open(archive, "w:xz") as tar:
                def add_bytes(name: str, data: bytes, mode: int = 0o644):
                    info = tarfile.TarInfo(name)
                    info.size = len(data)
                    info.mode = mode
                    tar.addfile(info, io.BytesIO(data))

                add_bytes("dwproton-test/proton", b"#!/bin/sh\n", 0o755)
                add_bytes("dwproton-test/files/bin/wine", b"#!/bin/sh\n", 0o755)
                add_bytes("dwproton-test/protonfixes/gamefixes-b/292030.py", b"# fix\n")
                link = tarfile.TarInfo("dwproton-test/protonfixes/gamefixes-a/umu-292030.py")
                link.type = tarfile.SYMTYPE
                link.linkname = "../gamefixes-b/292030.py"
                tar.addfile(link)
            dest = CLI_MOD.install_runner_from_archive(archive, tmp_path / "runners", "dwproton-test")
            linked = dest / "protonfixes" / "gamefixes-a" / "umu-292030.py"
            self.assertTrue(linked.is_symlink())
            self.assertTrue(linked.is_file())

    def test_install_runner_rejects_escaping_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            archive = tmp_path / "dwproton-evil-link.tar.xz"
            with tarfile.open(archive, "w:xz") as tar:
                info = tarfile.TarInfo("dwproton-test/proton")
                info.size = 4
                tar.addfile(info, io.BytesIO(b"test"))
                link = tarfile.TarInfo("dwproton-test/evil")
                link.type = tarfile.SYMTYPE
                link.linkname = "../../outside"
                tar.addfile(link)
            with self.assertRaises(CLI_MOD.CliError):
                CLI_MOD.install_runner_from_archive(archive, tmp_path / "runners", "dwproton-test")

    def test_install_runner_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            archive = tmp_path / "bad.tar.xz"
            with tarfile.open(archive, "w:xz") as tar:
                info = tarfile.TarInfo("../evil")
                info.size = 1
                tar.addfile(info, io.BytesIO(b"x"))
            with self.assertRaises(CLI_MOD.CliError):
                CLI_MOD.install_runner_from_archive(archive, tmp_path / "runners", "bad")


class CliInstallAndListTests(unittest.TestCase):
    def test_install_offline_archive_and_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            archive = home / "dwproton-test.tar.xz"
            digest = make_fake_dwproton_tarball(archive)
            result = run_cli(
                [
                    "dwproton",
                    "install",
                    "dwproton-test",
                    "--target",
                    "flatpak",
                    "--archive",
                    str(archive),
                    "--sha512",
                    digest,
                ],
                home=home,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            runner = home / ".var/app/net.lutris.Lutris/data/lutris/runners/wine/dwproton-test-x86_64"
            self.assertTrue((runner / "proton").is_file())

            listed = run_cli(["dwproton", "list", "--target", "flatpak", "--json"], home=home)
            self.assertEqual(listed.returncode, 0, listed.stderr)
            payload = json.loads(listed.stdout)
            self.assertIn("dwproton-test-x86_64", [r["name"] for r in payload["runners"]])

            # Without --force it should be idempotent and not fail.
            again = run_cli(
                [
                    "dwproton",
                    "install",
                    "dwproton-test",
                    "--target",
                    "flatpak",
                    "--archive",
                    str(archive),
                    "--sha512",
                    digest,
                ],
                home=home,
            )
            self.assertEqual(again.returncode, 0, again.stderr + again.stdout)
            self.assertIn("已安装", again.stdout)

    def test_install_offline_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            archive = home / "dwproton-test.tar.xz"
            make_fake_dwproton_tarball(archive)
            result = run_cli(
                [
                    "dwproton",
                    "install",
                    "dwproton-test",
                    "--target",
                    "flatpak",
                    "--archive",
                    str(archive),
                    "--sha512",
                    "0" * 128,
                ],
                home=home,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("SHA512", result.stderr)
            runner = home / ".var/app/net.lutris.Lutris/data/lutris/runners/wine/dwproton-test-x86_64"
            self.assertFalse(runner.exists())


class DoctorSnapshotTests(unittest.TestCase):
    def test_doctor_json_skip_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = run_cli(
                ["doctor", "--target", "flatpak", "--skip-network", "--json"],
                home=Path(tmp),
            )
            self.assertIn(result.returncode, (0, 1), result.stderr)
            report = json.loads(result.stdout)
            self.assertIn("checks", report)
            self.assertIn("summary", report)
            self.assertEqual(report["target"]["kind"], "flatpak")
            self.assertIn("versions", report)
            names = [c["name"] for c in report["checks"]]
            self.assertIn("系统", names)
            self.assertIn("国服官方入口", names)

    def test_snapshot_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            out = home / "snapshot.json"
            result = run_cli(
                [
                    "snapshot",
                    "--target",
                    "flatpak",
                    "--skip-network",
                    "--out",
                    str(out),
                    "--label",
                    "unit-test",
                ],
                home=home,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            data = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(data["label"], "unit-test")
            self.assertIn("target", data)


class PrefixTests(unittest.TestCase):
    def make_prefix(self, home: Path) -> Path:
        prefix = home / "Games" / "arknights-endfield"
        launcher_dir = prefix / "drive_c" / "Program Files" / "Hypergryph Launcher"
        games_dir = launcher_dir / "games" / "Endfield Game"
        games_dir.mkdir(parents=True)
        (launcher_dir / "Launcher.exe").write_bytes(b"launcher")
        (games_dir / "Endfield.exe").write_bytes(b"game-data")
        (prefix / "system.reg").write_text("registry", encoding="utf-8")
        user_log = prefix / "drive_c" / "users" / "player" / "AppData" / "Local" / "Hypergryph" / "launcher.log"
        user_log.parent.mkdir(parents=True)
        user_log.write_text("player@example.com token=secret123\n", encoding="utf-8")
        return prefix

    def test_backup_prefix_excludes_game_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.make_prefix(home)
            out = home / "backup.tar.gz"
            result = run_cli(["backup-prefix", "--out", str(out)], home=home)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            with tarfile.open(out, "r:gz") as tar:
                names = tar.getnames()
                self.assertIn("./system.reg", names)
                self.assertIn("./drive_c/Program Files/Hypergryph Launcher/Launcher.exe", names)
                self.assertFalse(any("Endfield Game" in name for name in names))
                self.assertIn("endfield-cn-backup.json", names)
            self.assertIn("已排除游戏本体", result.stdout)

    def test_backup_prefix_include_game(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.make_prefix(home)
            out = home / "backup-game.tar.gz"
            result = run_cli(["backup-prefix", "--include-game", "--out", str(out)], home=home)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            with tarfile.open(out, "r:gz") as tar:
                names = tar.getnames()
                self.assertTrue(any("Endfield Game/Endfield.exe" in name for name in names))

    def test_reset_prefix_keep_game(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            prefix = self.make_prefix(home)
            result = run_cli(
                ["reset-prefix", "--prefix", str(prefix), "--yes", "--keep-game"],
                home=home,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertFalse(prefix.exists())
            backups = list((home / "Games").glob("arknights-endfield.bak-*"))
            saved = list((home / "Games").glob("arknights-endfield.saved-games-*"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(len(saved), 1)
            self.assertTrue((backups[0] / "system.reg").is_file())
            self.assertTrue((saved[0] / "Endfield Game" / "Endfield.exe").is_file())

    def test_logs_archive_redacts_basic_info(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            self.make_prefix(home)
            cache = home / ".var/app/net.lutris.Lutris/cache/lutris"
            cache.mkdir(parents=True)
            (cache / "lutris.log").write_text(
                f"home={home} email=player@example.com token=secret123\n",
                encoding="utf-8",
            )
            out = home / "logs.tgz"
            result = run_cli(
                ["logs", "--target", "flatpak", "--out", str(out), "--skip-network"],
                home=home,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            with tarfile.open(out, "r:gz") as tar:
                names = tar.getnames()
                self.assertIn("doctor.txt", names)
                self.assertIn("versions.env", names)
                lutris_log = tar.extractfile("lutris.log").read().decode("utf-8")
                self.assertNotIn(str(home), lutris_log)
                self.assertIn("home=~ ", lutris_log)
                self.assertIn("<email>", lutris_log)
                self.assertNotIn("secret123", lutris_log)
                prefix_logs = [n for n in names if n.startswith("prefix-logs/")]
                self.assertTrue(prefix_logs)
                self.assertTrue(any(n.endswith("launcher.log") for n in prefix_logs))


if __name__ == "__main__":
    unittest.main()
