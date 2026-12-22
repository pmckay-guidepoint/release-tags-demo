import json
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

import server


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = server.make_server("127.0.0.1", 0)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def get(self, path):
        with urllib.request.urlopen(self.base + path) as resp:
            return resp.status, json.load(resp)

    def test_health(self):
        self.assertEqual(self.get("/healthz"), (200, {"status": "ok"}))

    def test_root_reports_build(self):
        env = {"APP_VERSION": "v1.5.0", "APP_COMMIT": "abc1234", "APP_ENV": "qa"}
        with mock.patch.dict("os.environ", env):
            status, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertEqual(body["version"], "v1.5.0")
        self.assertEqual(body["commit"], "abc1234")
        self.assertEqual(body["environment"], "qa")
        self.assertEqual(body["started_at"], server.STARTED_AT)

    def test_unknown_path_is_404(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.get("/nope")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
