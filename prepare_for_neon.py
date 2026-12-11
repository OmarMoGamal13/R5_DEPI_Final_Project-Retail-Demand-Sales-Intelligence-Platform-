"""Make a Neon-friendly copy of the dump: removes the \\restrict lines and 'OWNER TO postgres' statements
(Neon has no 'postgres' role with that name). The original file is only read. Usage: python prepare_for_neon.py"""
import re
src, out = "retail_demand.sql", "retail_demand_neon.sql"
n = 0
with open(src, encoding="utf-8") as f, open(out, "w", encoding="utf-8") as g:
    for ln in f:
        if ln.startswith(("\\restrict", "\\unrestrict")) or re.match(r"^ALTER .* OWNER TO ", ln):
            n += 1; continue
        g.write(ln)
print(f"Wrote {out} (removed {n} lines). Original untouched.")
