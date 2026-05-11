import importlib.machinery
import importlib.util
import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

from click.testing import CliRunner


def load_cli():
    loader = importlib.machinery.SourceFileLoader("u60p_cli", "bin/u60p-cli")
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class Response:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        pass

    def json(self):
        return self.payload


class U60pCliTest(unittest.TestCase):
    def setUp(self):
        self.cli = load_cli()
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.cli.CONFIG_DIR = root / ".config" / "u60p-cli"
        self.cli.CONFIG_FILE = self.cli.CONFIG_DIR / "config.json"
        self.cli.LOCK_FILE = self.cli.CONFIG_DIR / "session.lock"
        self.cli.LEGACY_CONFIG_FILE = root / ".config" / "u60p" / "config.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_config_save_uses_private_file_permissions(self):
        self.cli.config_save({"router_ip": "192.168.0.1", "password": "secret"})

        mode = stat.S_IMODE(os.stat(self.cli.CONFIG_FILE).st_mode)
        self.assertEqual(mode, 0o600)
        self.assertEqual(self.cli.config_load()["password"], "secret")

    def test_version_command(self):
        result = CliRunner().invoke(self.cli.main, ["version"])

        self.assertEqual(result.exit_code, 0)
        self.assertEqual(result.output.strip(), f"u60p-cli {self.cli.__version__}")

    def test_version_option(self):
        result = CliRunner().invoke(self.cli.main, ["--version"])

        self.assertEqual(result.exit_code, 0)
        self.assertEqual(result.output.strip(), f"u60p-cli, version {self.cli.__version__}")

    def test_config_command_updates_router_ip_without_password(self):
        self.cli.config_save({"router_ip": "192.168.0.1", "password": "secret"})

        result = CliRunner().invoke(
            self.cli.main,
            ["config", "--router-ip", "192.168.1.1"],
        )

        self.assertEqual(result.exit_code, 0)
        self.assertEqual(self.cli.config_load()["router_ip"], "192.168.1.1")
        self.assertEqual(self.cli.config_load()["password"], "secret")

    def test_legacy_config_is_read_when_new_config_is_missing(self):
        self.cli.LEGACY_CONFIG_FILE.parent.mkdir(parents=True)
        self.cli.LEGACY_CONFIG_FILE.write_text(
            json.dumps({"router_ip": "10.0.0.1", "password": "old"}),
        )

        self.assertEqual(self.cli.config_load()["router_ip"], "10.0.0.1")

    def test_expired_session_reauthenticates_and_retries(self):
        class FakeHttp:
            def __init__(self):
                self.modules = []

            def post(self, url, json, headers):
                module = json["params"][1]
                self.modules.append(module)
                if module == "protected":
                    if self.modules.count("protected") == 1:
                        return Response({"result": [6]})
                    return Response({"result": [0, {"ok": True}]})
                if module == "zwrt_web" and json["params"][2] == "web_login_info":
                    return Response({"result": [0, {"zte_web_sault": "salt"}]})
                if module == "zwrt_web" and json["params"][2] == "web_login":
                    return Response({"result": [0, {"result": 0, "ubus_rpc_session": "fresh"}]})
                raise AssertionError(f"unexpected module {module}")

            def close(self):
                pass

        client = self.cli.Client(password="secret")
        client._stok = "expired"
        client._http = FakeHttp()

        self.assertEqual(client.call("protected", "method"), {"ok": True})
        self.assertEqual(client._stok, "fresh")

    def test_login_failure_raises_helpful_error(self):
        class FakeHttp:
            def post(self, url, json, headers):
                module = json["params"][1]
                method = json["params"][2]
                if module == "zwrt_web" and method == "web_login_info":
                    return Response({"result": [0, {"zte_web_sault": "salt"}]})
                if module == "zwrt_web" and method == "web_login":
                    return Response({
                        "result": [0, {
                            "result": 1,
                            "msg": "login fail.",
                            "login_fail_num": 4,
                        }]
                    })
                raise AssertionError(f"unexpected call {module}.{method}")

            def close(self):
                pass

        client = self.cli.Client(password="secret")
        client._http = FakeHttp()

        with self.assertRaises(self.cli.LoginError) as ctx:
            client.login()

        self.assertIn("overlapping management sessions", str(ctx.exception))
        self.assertIn("4 failed login attempt", str(ctx.exception))

    def test_get_client_reports_login_failure_without_traceback(self):
        class FakeClient:
            def __init__(self, router_ip, password):
                self._session_lock = None

            def login(self):
                raise self_cli.LoginError({
                    "result": 1,
                    "msg": "login fail.",
                    "login_fail_num": 2,
                })

            def close(self):
                if self._session_lock is not None:
                    self._session_lock.release()
                    self._session_lock = None

        self_cli = self.cli
        self.cli.config_save({"router_ip": "192.168.0.1", "password": "secret"})
        original_client = self.cli.Client
        self.cli.Client = FakeClient
        try:
            result = CliRunner().invoke(self.cli.main, ["status"])
        finally:
            self.cli.Client = original_client

        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("overlapping management sessions", result.output)
        self.assertNotIn("Traceback", result.output)


if __name__ == "__main__":
    unittest.main()
