import zipfile,py_compile,sys
with zipfile.ZipFile("Viva Saúde.exe","a",zipfile.ZIP_DEFLATED) as z:
    for name in ("desktop","app","fila","teste"):
        path = py_compile.compile(name+".py",doraise=True)
        z.write(path,("__main__" if name=="desktop" else name)+".pyc")
