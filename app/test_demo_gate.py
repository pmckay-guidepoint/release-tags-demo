import unittest

import demo_gate


class DemoGateTest(unittest.TestCase):
    def test_gate_is_open(self):
        self.assertEqual(
            demo_gate.GATE,
            "pass",
            "The demo gate is closed. Set GATE back to 'pass' in app/demo_gate.py.",
        )


if __name__ == "__main__":
    unittest.main()
