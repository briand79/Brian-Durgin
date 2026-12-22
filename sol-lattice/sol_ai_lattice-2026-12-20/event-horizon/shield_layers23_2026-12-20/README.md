# Shield layers 2 and 3

This folder is not empty. It contains a paper/simulation study, not a
validated physical shield or authorization to build one.

- [Study and limitations](SHIELD_LAYERS23_2026-12-20.md)
- [Master note](MASTER_NOTE.md)
- [Recorded results](results.json) and [historical test output](test_output.txt)
- [Calculation code](shield_layers.py), [tests](test_shield_layers.py),
  and [test runner](run_tests.py)
- [Recomputation output](recompute_output.txt)

GitHub displays Python files when clicked; it does not run them. To run this
package's tests on a computer with Python, open a terminal in this folder and
run `python run_tests.py`. The saved output is historical, not a new test run.

The study refers to a cheat-sheet PNG that is not present. Its
[generator](make_cheat_sheet.py) and the results it reads are available, but
the missing image is not the original. The generator expects Pillow and Linux
DejaVu fonts.
