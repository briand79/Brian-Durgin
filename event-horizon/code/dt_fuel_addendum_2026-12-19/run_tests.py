import io
import unittest

loader = unittest.TestLoader()
suite = loader.discover(".", pattern="test_*.py")
stream = io.StringIO()
runner = unittest.TextTestRunner(stream=stream, verbosity=2)
result = runner.run(suite)
output = stream.getvalue()
with open("test_output.txt", "w") as handle:
    handle.write(output)
    handle.write("tests run: %d, failures: %d, errors: %d\n" % (result.testsRun, len(result.failures), len(result.errors)))
raise SystemExit(0 if result.wasSuccessful() else 1)
