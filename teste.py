import sqlite3
import fila

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE fila(id INTEGER PRIMARY KEY,setor INTEGER,guiche INTEGER,estado TEXT DEFAULT 'espera',chamada INTEGER)")
db.execute("INSERT INTO fila(setor) VALUES (1)")
db.commit()
fila.iniciar(db)
fila.iniciar(db)
assert db.execute("SELECT codigo FROM fila").fetchone() == ("S001",)
for n, code in [(1,"REP01"),(2,"EXA01"),(3,"FAR01"),(1,"REP02"),(2,"EXA02"),(3,"FAR02")]:
    assert code in fila.executar(db,"emitir",n)
for _ in range(3):
    assert not fila.executar(db,"chamar")
assert "ocupados" in fila.executar(db,"chamar")
assert db.execute("SELECT codigo,guiche FROM fila WHERE estado='ativo' ORDER BY chamada").fetchall() == [("S001",1),("REP01",2),("EXA01",3)]
fila.executar(db,"finalizar",2)
fila.executar(db,"chamar")
assert db.execute("SELECT codigo FROM fila WHERE guiche=2 AND estado='ativo'").fetchone() == ("FAR01",)
fila.iniciar(db)
for i in range(3,102):
    assert f"REP{i:02d}." in fila.executar(db,"emitir",1)
try:
    fila.executar(db,"emitir",4)
except ValueError:
    pass
else:
    raise AssertionError("Serviço removido ainda emite senhas")
db.execute("INSERT INTO fila(setor,codigo) VALUES (4, 'CAX01')")
db.commit()
fila.iniciar(db)
assert fila.nome_servico(4) == "Senha anterior"
print("OK")

