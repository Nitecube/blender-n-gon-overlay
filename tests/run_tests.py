"""Run the unit tests inside background Blender.

    "$BLENDER_EXE" -b --factory-startup --python-exit-code 1 --python tests/run_tests.py
"""

import os
import sys
import unittest

_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(_here), "src"))
sys.path.insert(0, _here)

suite = unittest.defaultTestLoader.discover(_here, pattern="test_*.py")
result = unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful():
    sys.exit(1)
