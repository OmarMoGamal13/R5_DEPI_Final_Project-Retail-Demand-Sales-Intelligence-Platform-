"""Load the pg_dump file (plain SQL) into a local SQLite file for analysis.
The original .sql dump is only read, never modified. Usage: python build_db.py [dump.sql] [out.db]"""
import re, sqlite3, sys, os
dump = sys.argv[1] if len(sys.argv) > 1 else "retail_demand.sql"
out = sys.argv[2] if len(sys.argv) > 2 else "retail_local.db"
if os.path.exists(out): os.remove(out)
con = sqlite3.connect(out)
tbl_re = re.compile(r"^CREATE TABLE public\.(\w+) \(")
col_re = re.compile(r"^\s+(\w+) (character varying|text|integer|date|numeric)")
types = {"character varying": "TEXT", "text": "TEXT", "integer": "INTEGER", "date": "TEXT", "numeric": "REAL"}
schema, cur = {}, None
with open(dump, encoding="utf-8") as f:
    lines = f.read().split("\n")
for ln in lines:
    m = tbl_re.match(ln)
    if m: cur = m.group(1); schema[cur] = []; continue
    if cur:
        if ln.startswith(");"): cur = None; continue
        c = col_re.match(ln)
        if c: schema[cur].append((c.group(1), types[c.group(2)]))
for t, cols in schema.items():
    con.execute(f"CREATE TABLE {t} (" + ", ".join(f"{c} {ty}" for c, ty in cols) + ")")
i = 0
while i < len(lines):
    m = re.match(r"^COPY public\.(\w+) \((.*)\) FROM stdin;", lines[i])
    if m:
        t, cols = m.group(1), [c.strip() for c in m.group(2).split(",")]
        i += 1; rows = []
        while lines[i] != "\\.":
            rows.append([None if v == "\\N" else v for v in lines[i].split("\t")]); i += 1
        con.executemany(f"INSERT INTO {t} ({','.join(cols)}) VALUES ({','.join('?'*len(cols))})", rows)
        print(t, len(rows))
    i += 1
con.commit(); con.close()
