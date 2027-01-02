import unittest
from collections import deque

from simulator import IMAGE, run


class BootTests(unittest.TestCase):
    def simulate(self, commands):
        keys = deque(commands)
        output = []

        def read_key():
            if not keys:
                raise EOFError("Unexpected keyboard read")
            return keys.popleft()

        run(IMAGE.read_bytes(), read_key, output.append)
        return "".join(output)

    def test_commands_and_unknown_command(self):
        output = self.simulate(b"help\rabout\rwhat\rhalt\r")
        self.assertTrue(output.startswith("\x1b[2J\x1b[H"))
        self.assertIn("C Omega boot prototype", output)
        self.assertIn("help about clear halt", output)
        self.assertIn("no lattice core or hardware control", output)
        self.assertIn("Unknown command. Type help.", output)
        self.assertTrue(output.endswith("Halted.\r\n"))

    def test_backspace_and_overlong_input(self):
        output = self.simulate(b"helx\x08p\r" + b"x" * 40 + b"\rhalt\r")
        self.assertIn("help about clear halt", output)
        self.assertIn("x" * 31 + "\r\n", output)
        self.assertNotIn("x" * 32, output)
        self.assertIn("Unknown command. Type help.", output)

    def test_clear(self):
        output = self.simulate(b"clear\rhalt\r")
        self.assertIn("\x1b[2J\x1b[H", output)

    def test_invalid_image_is_rejected(self):
        with self.assertRaises(ValueError):
            run(b"not an image", lambda: 0, lambda _: None)


if __name__ == "__main__":
    unittest.main()
