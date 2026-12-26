"""Windowed launcher and packaged integration check for the Windows build."""
import multiprocessing
from pathlib import Path
import sys
import traceback


def check():
    import unittest
    import app
    import test_monitor
    import test_vision
    import vision

    # A missing bundled model must fail the offline check.
    def offline(*args, **kwargs):
        raise RuntimeError("Unexpected network access during offline test")

    vision.urlopen = offline
    root = app.tk.Tk()
    gui = app.App(root)
    root.update()
    gui.switch("demo")
    root.update()
    gui.quit()
    suite = unittest.TestSuite(
        unittest.defaultTestLoader.loadTestsFromModule(module)
        for module in (test_monitor, test_vision)
    )
    with open("self-test.log", "w", encoding="utf-8") as log:
        result = unittest.TextTestRunner(stream=log, verbosity=2).run(suite)
    return result.wasSuccessful() and result.testsRun >= 9


if __name__ == "__main__":
    multiprocessing.freeze_support()
    if sys.argv[1:] == ["--self-test"]:
        try:
            passed = check()
        except Exception:
            Path("self-test.log").write_text(traceback.format_exc(), encoding="utf-8")
            passed = False
        sys.exit(0 if passed else 1)
    from app import App, tk
    root = tk.Tk()
    App(root)
    root.mainloop()
