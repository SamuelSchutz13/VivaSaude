import sys, pathlib, traceback
root = pathlib.Path(sys.argv[0]).resolve().parent
try:
    import fila
    fila.ROOT = root
    if "--check" in sys.argv:
        import teste
        assert (root / "logo.png").exists()
    else:
        import runpy
        runpy.run_module("app", run_name="__main__")
except Exception:
    (root / "viva-erro.log").write_text(traceback.format_exc(),encoding="utf-8")
    sys.exit(1)
