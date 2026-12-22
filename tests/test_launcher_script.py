from pathlib import Path
import json
import os
import plistlib
import sys
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "启动 oixCloud.command"


class LauncherScriptTest(unittest.TestCase):
    def test_launcher_chinese_messages_have_no_terminal_full_stop(self):
        for line in SCRIPT.read_text(encoding="utf-8").splitlines():
            self.assertNotIn('。"', line)
            self.assertNotIn("。'", line)
            self.assertFalse(line.endswith("。"))

    def test_launcher_menu_orders_temporary_before_persistent(self):
        text = SCRIPT.read_text(encoding="utf-8")

        temporary = text.index("1. 临时启动")
        persistent = text.index("2. 常驻启动")
        uninstall = text.index("3. 卸载自动启动")

        self.assertLess(temporary, persistent)
        self.assertLess(persistent, uninstall)

    def test_launcher_can_select_uninstall_without_update(self):
        text = SCRIPT.read_text(encoding="utf-8")

        choose_before_update = text.index('launch_mode="$(choose_launch_mode)"')
        uninstall_before_update = text.index('if [[ "$launch_mode" == "uninstall" ]]')
        update_after_uninstall = text.index("update_if_needed || update_status=$?")

        self.assertLess(choose_before_update, uninstall_before_update)
        self.assertLess(uninstall_before_update, update_after_uninstall)
        self.assertIn("launchctl unload -w", text)
        self.assertIn('/bin/rm -f "$PLIST_PATH"', text)

    def test_launcher_bounds_and_verifies_release_download(self):
        text = SCRIPT.read_text(encoding="utf-8")

        self.assertIn('MAX_DOWNLOAD_BYTES=$((64 * 1024 * 1024))', text)
        self.assertIn('--max-filesize "$MAX_DOWNLOAD_BYTES"', text)
        self.assertIn(
            'verify_release_binary "$temp_bin" "$expected_digest" "$latest_tag"',
            text,
        )
        self.assertIn('is_valid_release_tag "$latest_tag"', text)
        self.assertIn('is_trusted_download_url "$download_url" "$latest_tag"', text)
        self.assertIn("/^v[0-9]+(?:\\.[0-9]+){1,2}$/", text)
        self.assertIn("/^sha256:[0-9a-f]{64}$/i", text)

    @unittest.skipUnless(sys.platform == "darwin", "Requires the macOS launcher")
    def test_old_app_backup_requires_matching_metadata_and_consent(self):
        for team, consent, symlink, prompted, moved in [
            ("WJHBZFHR7D", True, False, True, True),
            ("WJHBZFHR7D", False, False, True, False),
            ("A2GYGN77SN", True, False, True, True),
            ("A2GYGN77SN", False, False, True, False),
            ("unrelated", True, False, False, False),
            ("WJHBZFHR7D", True, True, False, False),
        ]:
            with self.subTest(team=team, consent=consent, symlink=symlink), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                app = root / "Applications/oixCloud Helper.app"
                app.parent.mkdir()
                target = root / "elsewhere" if symlink else app
                target.mkdir()
                (target / "marker").write_text("old")
                if symlink:
                    app.symlink_to(target)
                stub = root / "codesign"
                stub.write_text("#!/bin/sh\necho header\necho Identifier=oixcloud-external-proxy-program\n"
                                f"echo TeamIdentifier={team}\n")
                stub.chmod(0o755)
                script = root / "test.command"
                script.write_text(SCRIPT.read_text().replace("/usr/bin/codesign", self.shell_quote(str(stub))))
                command = f"""
                    source ./test.command
                    confirm_app_backup() {{ touch prompted; return {0 if consent else 1}; }}
                    log() {{ :; }}
                    offer_app_backup || exit 1
                    offer_app_backup
                """
                subprocess.run(["/bin/zsh", "-c", command], cwd=root, check=True,
                               env={**os.environ, "HOME": str(root), "OIX_LAUNCHER_SOURCE_ONLY": "1"})
                self.assertEqual((root / "prompted").exists(), prompted)
                self.assertEqual(app.exists(), not moved)
                backups = list(app.parent.glob("*.backup.*/oixCloud Helper.app.disabled"))
                self.assertEqual(len(backups), int(moved))
                self.assertEqual(((backups[0] if moved else app) / "marker").read_text(), "old")

    @unittest.skipUnless(sys.platform == "darwin", "Requires the macOS launcher")
    def test_invalid_installed_command_cannot_trigger_backup_or_start(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            candidate = root / "unsigned"
            candidate.write_text("#!/bin/sh\nexit 0\n")
            candidate.chmod(0o755)
            command = f"""
                source {self.shell_quote(str(SCRIPT))}
                INSTALL_PATH="$HOME/unsigned"
                alert() {{ touch alerted; }}
                offer_app_backup() {{ touch prompted; }}
                log() {{ :; }}
                start_temporarily() {{ touch started; }}
                launch_program temporary
            """
            result = subprocess.run(["/bin/zsh", "-c", command], cwd=root,
                                    env={**os.environ, "HOME": str(root), "OIX_LAUNCHER_SOURCE_ONLY": "1"})
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue((root / "alerted").exists())
            self.assertFalse((root / "prompted").exists())
            self.assertFalse((root / "started").exists())

    def test_launcher_leaves_quarantine_intact(self):
        self.assertFalse(any("com.apple.quarantine" in line for line in SCRIPT.read_text().splitlines()))

    def run_install(self, root, action, scope=""):
        # Redirect the system destination and never invoke sudo or launchctl on the host.
        script = root / "launcher.command"
        script.write_text(SCRIPT.read_text().replace("/usr/local/bin/", "$HOME/system/bin/")
                          .replace("/usr/bin/sudo", "unexpected_sudo")
                          .replace("/usr/bin/xattr", "/usr/bin/false")
                          .replace("/bin/launchctl", "/usr/bin/false"))
        command = """
            source ./launcher.command
            unexpected_sudo() { touch attempted-sudo; return 1; }
            log() { :; }
            alert() { print -u2 -- "$*"; }
            notify() { :; }
            verify_signature() { [[ -x "$1" ]]; }
            PROGRAM_PATH="$HOME/new"
            ASSET_PATH="$HOME/cache"
            start_with_launch_agent() { write_launch_agent; }
        """ + action
        return subprocess.run(["/bin/zsh", "-c", command], cwd=root, capture_output=True, text=True,
                              env={**os.environ, "HOME": str(root), "OIX_INSTALL_SCOPE": scope,
                                   "OIX_LAUNCHER_SOURCE_ONLY": "1", "OIX_LAUNCH_MODE": "launchagent",
                                   "OIX_NO_LAUNCH": "0"}, timeout=10)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_user_install_migrates_login_item_without_touching_system_command(self):
        name = "oixcloud-external-proxy-program"
        with tempfile.TemporaryDirectory(prefix="oix test ") as directory:
            root = Path(directory)
            system = root / "system/bin" / name
            system.parent.mkdir(parents=True)
            system.write_text("old")
            login = root / "Library/LaunchAgents/com.oixcloud.external-proxy-program.tray.plist"
            login.parent.mkdir(parents=True)
            login.write_bytes(plistlib.dumps({"ProgramArguments": [str(system), "--tray"]}))
            candidate = root / "new"
            candidate.write_text(f"#!/bin/sh\necho {name} v0.1.4\n")
            candidate.chmod(0o755)
            result = self.run_install(root, """
                update_if_needed() { return 2; }
                main
            """)
            self.assertEqual(result.returncode, 0, result.stderr)
            target = root / ".local/bin" / name
            self.assertEqual(target.read_bytes(), candidate.read_bytes())
            self.assertEqual(system.read_text(), "old")
            self.assertFalse((root / "attempted-sudo").exists())
            self.assertEqual(plistlib.loads(login.read_bytes())["ProgramArguments"], [str(target), "--tray"])

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_offline_launch_uses_existing_system_install_without_copying(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            system = root / "system/bin/oixcloud-external-proxy-program"
            system.parent.mkdir(parents=True)
            system.write_text('#!/bin/sh\nprintf "%s %s" "$0" "$1"\n')
            system.chmod(0o755)
            result = self.run_install(root, """
                update_if_needed() { return 2; }
                OIX_LAUNCH_MODE=temporary
                main
            """)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, f"{system} --tray")
            self.assertFalse((root / ".local").exists())

            # An old signing team's executable cache must not mask a valid installed copy.
            stale = root / "new"
            stale.write_text("#!/bin/sh\ntouch stale-started\n")
            stale.chmod(0o755)
            result = self.run_install(root, """
                update_if_needed() { return 2; }
                verify_signature() { [[ "$1" == "$SYSTEM_INSTALL_PATH" ]]; }
                OIX_LAUNCH_MODE=temporary
                main
            """)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, f"{system} --tray")
            self.assertFalse((root / "stale-started").exists())

    @unittest.skipUnless(sys.platform == "darwin" and os.getuid() != 0, "Requires unprivileged macOS")
    def test_only_explicit_system_install_can_request_admin(self):
        for scope, folder in [("", ".local"), ("system", "system")]:
            with self.subTest(scope=scope), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                target = root / folder / "bin"
                target.mkdir(parents=True)
                target.chmod(0o555)
                try:
                    result = self.run_install(root, """
                        verify_release_binary() { [[ "$1" == "$PROGRAM_PATH" ]]; }
                        ensure_installed_command sha256:test v0.1.4
                    """, scope)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual((root / "attempted-sudo").exists(), scope == "system")
                finally:
                    target.chmod(0o755)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_failed_post_validation_preserves_previous_install(self):
        for scope, folder in [("user", ".local"), ("system", "system")]:
            with self.subTest(scope=scope), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                target = root / folder / "bin/oixcloud-external-proxy-program"
                target.parent.mkdir(parents=True)
                target.write_text("old")
                (root / "new").write_text("new")
                result = self.run_install(root, """
                    verify_release_binary() {
                        if [[ "$1" == "$INSTALL_PATH" ]]; then
                            [[ "$(cat "$1")" == new ]] && touch post-validation
                            return 1
                        fi
                        return 0
                    }
                    ensure_installed_command sha256:test v0.1.4
                """, scope)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue((root / "post-validation").exists(), result.stderr)
                self.assertEqual(target.read_text(), "old")
                self.assertEqual(list(target.parent.iterdir()), [target])
                self.assertFalse((root / "attempted-sudo").exists())

    def test_local_replacement_restores_previous_file_after_term(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            target = root / "target"
            source.write_text("new", encoding="utf-8")
            target.write_text("old", encoding="utf-8")
            source.chmod(0o755)
            target.chmod(0o755)
            command = f'''
              export OIX_LAUNCHER_SOURCE_ONLY=1
              source {self.shell_quote(str(SCRIPT))}
              verify_release_binary() {{
                if [[ "$1" == "$target_path" ]]; then kill -TERM $$; fi
                return 0
              }}
              replace_local_binary {self.shell_quote(str(source))} {self.shell_quote(str(target))} sha256:test v0.0.24
            '''
            result = subprocess.run(
                ["/bin/zsh", "-c", command],
                cwd=ROOT,
                env={**os.environ, "OIX_LAUNCHER_SOURCE_ONLY": "1"},
                check=False,
                capture_output=True,
                text=True,
            )

            self.assertEqual(result.returncode, 130, result.stderr)
            self.assertEqual(target.read_text(encoding="utf-8"), "old")
            self.assertEqual(list(root.glob("target.new.*")), [])
            self.assertEqual(list(root.glob("target.backup.*")), [])

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS plutil and launch-agent semantics")
    def test_launch_agent_atomically_replaces_read_only_plist_and_escapes_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            agents = root / "LaunchAgents"
            agents.mkdir()
            target = agents / "com.example.oixcloud-test.plist"
            target.write_text("old configuration")
            target.chmod(0o444)
            program = root / "oix & cloud <program>"
            result = self.run_launch_agent_fixture(root, target, program)
            self.assertEqual(result.returncode, 0, result.stderr)
            with target.open("rb") as handle:
                plist = plistlib.load(handle)
            self.assertEqual(plist["ProgramArguments"], [str(program), "--tray"])
            self.assertEqual(plist["StandardOutPath"], str(root / "logs" / "a&b<log>.log"))
            self.assertEqual(target.stat().st_mode & 0o777, 0o644)
            self.assertEqual(list(agents.iterdir()), [target])

    @unittest.skipUnless(sys.platform == "darwin" and os.geteuid() != 0, "Requires macOS user permissions")
    def test_failed_plist_write_does_not_stop_existing_service(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            agents = root / "LaunchAgents"
            agents.mkdir()
            target = agents / "com.example.oixcloud-test.plist"
            target.write_text("keep existing configuration")
            agents.chmod(0o500)
            try:
                result = self.run_launch_agent_fixture(root, target, root / "program", start=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(target.read_text(), "keep existing configuration")
                self.assertFalse((root / "launchctl-called").exists())
            finally:
                agents.chmod(0o700)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launch-agent semantics")
    def test_launch_agent_does_not_overwrite_symlink_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            agents = root / "LaunchAgents"
            agents.mkdir()
            existing = root / "other.plist"
            existing.write_text("unrelated configuration")
            target = agents / "com.example.oixcloud-test.plist"
            target.symlink_to(existing)
            result = self.run_launch_agent_fixture(root, target, root / "program")
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(target.is_symlink())
            self.assertEqual(existing.read_text(), "unrelated configuration")

    def run_launch_agent_fixture(self, root, target, program, start=False):
        # Any accidental service operation is recorded locally, never executed
        # against the real GUI session, even when testing a broken guard.
        stub = root / "launchctl-stub"
        stub.write_text("#!/bin/sh\ntouch " + self.shell_quote(str(root / "launchctl-called")) + "\nexit 1\n")
        stub.chmod(0o755)
        source = root / "launcher.command"
        source.write_text(SCRIPT.read_text().replace("/bin/launchctl", self.shell_quote(str(stub))))
        command = f"""
          export OIX_LAUNCHER_SOURCE_ONLY=1
          source {self.shell_quote(str(source))}
          PLIST_LABEL=com.example.oixcloud-test
          PLIST_PATH={self.shell_quote(str(target))}
          TRAY_LOG_DIR={self.shell_quote(str(root / 'logs'))}
          TRAY_LOG_FILE={self.shell_quote(str(root / 'logs' / 'a&b<log>.log'))}
          INSTALL_PATH={self.shell_quote(str(program))}
          log() {{ :; }}
          alert() {{ :; }}
          {'start_with_launch_agent' if start else 'write_launch_agent'}
        """
        return subprocess.run(["/bin/zsh", "-c", command], capture_output=True, text=True,
                              timeout=10, env={**os.environ, "OIX_LAUNCHER_SOURCE_ONLY": "1"})

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_disabled_service_is_enabled_before_bootstrap(self):
        result, calls = self.run_service_fixture("disabled")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertLess(calls.index("enable"), calls.index("bootstrap"))
        self.assertIn("notify:oixCloud 已启动", result.stdout)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_registered_but_exited_service_is_not_reported_started(self):
        result, _ = self.run_service_fixture("exited")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("notify:oixCloud 已启动", result.stdout)
        self.assertIn("last exit code = 78", result.stdout)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_service_that_immediately_exits_is_not_reported_started(self):
        result, _ = self.run_service_fixture("exits_after_first_poll")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("notify:oixCloud 已启动", result.stdout)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_enable_failure_preserves_existing_service(self):
        result, calls = self.run_service_fixture("enable_failed")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("bootout", calls)
        self.assertNotIn("bootstrap", calls)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_bootstrap_and_kickstart_failures_are_reported(self):
        for scenario in ("bootstrap_failed", "kickstart_failed"):
            with self.subTest(scenario=scenario):
                result, calls = self.run_service_fixture(scenario)
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertNotIn("notify:oixCloud 已启动", result.stdout)
                self.assertNotIn("load", calls)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_unwritable_service_log_preserves_plist_and_running_service(self):
        result, calls = self.run_service_fixture("unwritable_log")
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(calls, [])
        self.assertIn("plist:original", result.stdout)

    def run_service_fixture(self, scenario):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            calls = root / "calls"
            marker = root / "enabled"
            polls = root / "polls"
            stub = root / "launchctl"
            stub.write_text("#!" + sys.executable + "\n" + f"""
import pathlib, sys
command = sys.argv[1]
with open({str(calls)!r}, "a") as out:
    out.write(command + "\\n")
scenario = {scenario!r}
if command == "enable":
    if scenario == "enable_failed": sys.exit(1)
    pathlib.Path({str(marker)!r}).touch()
elif command == "bootstrap":
    if scenario == "bootstrap_failed": sys.exit(1)
    if scenario == "disabled" and not pathlib.Path({str(marker)!r}).exists(): sys.exit(1)
elif command == "kickstart" and scenario == "kickstart_failed":
    sys.exit(1)
elif command == "load":
    sys.exit(1)
elif command == "print":
    counter = pathlib.Path({str(polls)!r})
    count = int(counter.read_text()) if counter.exists() else 0
    counter.write_text(str(count + 1))
    if scenario == "exited" or (scenario == "exits_after_first_poll" and count > 0):
        print("state = waiting\\nlast exit code = 78")
    else:
        print("state = running\\npid = {os.getpid()}")
""")
            stub.chmod(0o755)
            source = root / "launcher.command"
            source.write_text(SCRIPT.read_text().replace("/bin/launchctl", self.shell_quote(str(stub))))
            target = root / "service.plist"
            target.write_text("original")
            log_file = root / "tray.log"
            if scenario == "unwritable_log":
                log_file.mkdir()
            command = f"""
              export OIX_LAUNCHER_SOURCE_ONLY=1
              source {self.shell_quote(str(source))}
              PLIST_LABEL=com.example.oixcloud-test
              LAUNCHD_SERVICE=gui/501/com.example.oixcloud-test
              PLIST_PATH={self.shell_quote(str(target))}
              TRAY_LOG_DIR={self.shell_quote(str(root))}
              TRAY_LOG_FILE={self.shell_quote(str(log_file))}
              INSTALL_PATH={self.shell_quote(str(root / 'program'))}
              LOG_FILE={self.shell_quote(str(root / 'launcher.log'))}
              log() {{ print -r -- "$*"; }}
              alert() {{ print -r -- "alert:$*"; }}
              notify() {{ print -r -- "notify:$*"; }}
              sleep() {{ :; }}
              start_with_launch_agent
              result=$?
              print -r -- "plist:$(cat {self.shell_quote(str(target))})"
              exit $result
            """
            result = subprocess.run(["/bin/zsh", "-c", command], capture_output=True, text=True,
                                    timeout=10, env={**os.environ, "OIX_LAUNCHER_SOURCE_ONLY": "1"})
            return result, calls.read_text().splitlines() if calls.exists() else []

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_api_failure_falls_back_to_pinned_release_and_checksum(self):
        result, urls = self.run_release_fixture()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("download:https://github.com/pickrui/oixcloud-external-proxy-program/releases/download/v0.0.31/oixcloud-external-proxy-program-arm64 sha256:" + "a" * 64 + " v0.0.31", result.stdout)
        self.assertEqual([url.split("/")[-1] for url in urls[-2:]], ["SHA256SUMS", "SHA256SUMS.sig"])

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_fallback_rejects_invalid_missing_or_duplicate_checksum(self):
        for manifest in ("", "bad  oixcloud-external-proxy-program-arm64\n",
                         ("a" * 64 + "  oixcloud-external-proxy-program-arm64\n") * 2,
                         "b" * 64 + "  wrong-asset\n"):
            with self.subTest(manifest=manifest):
                result, _ = self.run_release_fixture(manifest=manifest)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertNotIn("download:", result.stdout)
                self.assertNotIn("installed", result.stdout)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_fallback_rejects_untrusted_or_nonstable_release_redirect(self):
        for url in ("https://example.com/releases/tag/v0.0.31",
                    "https://github.com/pickrui/oixcloud-external-proxy-program/releases/tag/v0.0.32-beta",
                    "https://github.com/pickrui/oixcloud-external-proxy-program/releases/tag/v0.0.31/extra"):
            with self.subTest(url=url):
                result, urls = self.run_release_fixture(release_url=url)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertNotIn("download:", result.stdout)
                self.assertFalse(any(item.endswith("/SHA256SUMS") for item in urls))

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_failed_fallback_download_does_not_install(self):
        result, _ = self.run_release_fixture(download_fails=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("installed", result.stdout)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_api_answer_that_is_not_json_falls_back_without_showing_the_parser_error(self):
        # A 200 with nothing in it is what one network made of the API's answer.
        for body in ("", '{"tag_name":"v0.0.4', "<html>登录</html>", "[]", "null"):
            with self.subTest(body=body):
                result, urls = self.run_release_fixture(api_body=body)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("/releases/download/v0.0.31/oixcloud-external-proxy-program-arm64 sha256:" + "a" * 64 + " v0.0.31", result.stdout)
                self.assertEqual([url.split("/")[-1] for url in urls[-2:]], ["SHA256SUMS", "SHA256SUMS.sig"])
                self.assertNotIn("无法解析", result.stdout)
                self.assertNotIn("execution error", result.stdout + result.stderr)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_api_metadata_that_parses_needs_no_release_page(self):
        asset = "oixcloud-external-proxy-program-arm64"
        url = f"https://github.com/pickrui/oixcloud-external-proxy-program/releases/download/v0.0.40/{asset}"
        body = json.dumps({"tag_name": "v0.0.40", "assets": [
            {"name": asset, "browser_download_url": url, "digest": "sha256:" + "b" * 64}]})
        result, urls = self.run_release_fixture(api_body=body, manifest="b" * 64 + "  " + asset + "\n", sign_tag="v0.0.40")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"download:{url} sha256:{'b' * 64} v0.0.40", result.stdout)
        self.assertEqual(urls, ["https://api.github.com/repos/pickrui/oixcloud-external-proxy-program/releases/latest",
                                url.rsplit("/", 1)[0] + "/SHA256SUMS", url.rsplit("/", 1)[0] + "/SHA256SUMS.sig"])
        for tag in ["v0.0.40", "v0.0.39"]:
            result, _ = self.run_release_fixture(api_body=body, sign_tag=tag)
            self.assertNotEqual(result.returncode, 0)
            self.assertNotIn("download:", result.stdout)
        result, _ = self.run_release_fixture(sign_tag="v0.0.39")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("download:", result.stdout)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_github_json_without_this_asset_is_final_and_says_why(self):
        asset = "oixcloud-external-proxy-program-arm64"
        for body, reason in (('{"tag_name":"v0.0.40","assets":[]}', f"未找到发布文件：{asset}"),
                             ('{"tag_name":"latest","assets":[]}', "发布版本号格式无效"),
                             ('{"tag_name":"v0.0.40","assets":"none"}', "发布文件列表无效"),
                             ('{"tag_name":"v0.0.40","prerelease":true,"assets":[]}', "不是正式发布版本"),
                             (json.dumps({"tag_name": "v0.0.40", "assets": [{"name": asset, "browser_download_url":
                                 f"https://github.com/pickrui/oixcloud-external-proxy-program/releases/download/v0.0.39/{asset}"}]}), "发布文件地址无效")):
            with self.subTest(body=body):
                result, urls = self.run_release_fixture(api_body=body)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(f"无法解析最新发布版本元数据（{reason}", result.stdout)
                self.assertNotIn("download:", result.stdout)
                self.assertEqual(len(urls), 1)
                self.assertNotIn("execution error", result.stdout + result.stderr)

    @unittest.skipUnless(sys.platform == "darwin", "Requires macOS launcher")
    def test_installed_version_blocks_downgrades_and_unreadable_versions(self):
        for version, status in (("v0.0.32", 0), ("invalid", 2), ("", 2)):
            with self.subTest(version=version):
                result, _ = self.run_release_fixture(installed=version)
                self.assertEqual(result.returncode, status, result.stdout + result.stderr)
                self.assertNotIn("download:", result.stdout)
        updated, _ = self.run_release_fixture(installed="v0.0.9")
        self.assertEqual(updated.returncode, 0, updated.stdout + updated.stderr)
        self.assertIn("download:", updated.stdout)

    def run_release_fixture(self, manifest=None, release_url=None, download_fails=False, api_body=None, sign_tag="v0.0.31", installed=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            calls = root / "urls"
            if manifest is None:
                manifest = "a" * 64 + "  oixcloud-external-proxy-program-arm64\n"
            if release_url is None:
                release_url = "https://github.com/pickrui/oixcloud-external-proxy-program/releases/tag/v0.0.31"
            if installed is not None:
                command_file = root / "not-installed"
                command_file.write_text("#!/bin/sh\n" + (
                    f"echo oixcloud-external-proxy-program {installed}\n" if installed else "exit 1\n"))
                command_file.chmod(0o755)
            key = root / "fixture"
            subprocess.run(["/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-C", "fixture",
                            "-f", str(key)], check=True)
            public = key.with_suffix(".pub").read_text().split()[1]
            proof = subprocess.run(["/usr/bin/ssh-keygen", "-Y", "sign", "-f", str(key), "-n",
                                    "oixcloud-helper/" + sign_tag], input=manifest, text=True,
                                   capture_output=True, check=True).stdout
            stub = root / "curl"
            stub.write_text("#!" + sys.executable + "\n" + f"""
import pathlib, sys
url = sys.argv[-1]
with open({str(calls)!r}, "a") as out:
    out.write(url + "\\n")
if "api.github.com" in url:
    body = {api_body!r}
    if body is None:
        sys.exit(22)
    pathlib.Path(sys.argv[sys.argv.index("--output") + 1]).write_text(body)
elif url.endswith("/releases/latest"):
    print({release_url!r}, end="")
elif url.endswith("/SHA256SUMS.sig"):
    pathlib.Path(sys.argv[sys.argv.index("--output") + 1]).write_text({proof!r})
elif url.endswith("/SHA256SUMS"):
    output = sys.argv[sys.argv.index("--output") + 1]
    pathlib.Path(output).write_text({manifest!r})
else:
    sys.exit(99)
""")
            stub.chmod(0o755)
            source = root / "launcher.command"
            source.write_text(SCRIPT.read_text().replace("/usr/bin/curl", self.shell_quote(str(stub))))
            command = f"""
              export OIX_LAUNCHER_SOURCE_ONLY=1
              source {self.shell_quote(str(source))}
              UPDATE_PUBLIC_KEY="{public}"
              INSTALL_PATH="$HOME/not-installed"
              verify_signature() {{ [[ "$1" == "$INSTALL_PATH" ]]; }}
              ASSET_NAME=oixcloud-external-proxy-program-arm64
              PROGRAM_PATH={self.shell_quote(str(root / 'program'))}
              TAG_FILE={self.shell_quote(str(root / 'version'))}
              log() {{ print -r -- "$*"; }}
              download_and_install() {{ print -r -- "download:$*"; return {1 if download_fails else 0}; }}
              ensure_installed_command() {{ print installed; }}
              update_if_needed
            """
            result = subprocess.run(["/bin/zsh", "-c", command], capture_output=True, text=True,
                                    timeout=10, env={**os.environ, "OIX_LAUNCHER_SOURCE_ONLY": "1", "TMPDIR": str(root), "HOME": str(root)})
            self.assertEqual(list(root.glob("oixcloud-release.*")), [])
            self.assertEqual(list(root.glob("oixcloud-checksums.*")), [])
            return result, calls.read_text().splitlines() if calls.exists() else []

    @staticmethod
    def shell_quote(value):
        return "'" + value.replace("'", "'\"'\"'") + "'"


if __name__ == "__main__":
    unittest.main()
