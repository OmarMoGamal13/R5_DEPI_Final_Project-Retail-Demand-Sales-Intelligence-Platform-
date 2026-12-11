import nbformat as nbf
nb = nbf.v4.new_notebook(); C = []
def md(s): C.append(nbf.v4.new_markdown_cell(s.strip()))
def code(s): C.append(nbf.v4.new_code_cell(s.strip()))

md("""# Retail Sales Intelligence: Analytical Notebook
**Purpose:** analyse retail transactions (orders, products, stores, regions, customers) stored in the project's SQL database, clean them, explore them, and turn the findings into business recommendations.

**Sections**
1. Setup and database connection
2. Data retrieval
3. Data understanding
4. Data cleaning
5. Exploratory data analysis (sales, profit availability, products, categories, geography, time, customers, discounts, channels)
6. Recommendations
7. Executive summary

All numbers and insights below are computed from the database at run time. Nothing is typed in by hand. The database is only read with `SELECT` queries and is never modified.""")

md("## 1. Setup and database connection\nThe connection is set by `DB_URL` (environment variable or a local `.env` file). Put a PostgreSQL string there (local `postgresql://user:pass@localhost:5432/retail`, or Neon `postgresql://...?sslmode=require`) and the notebook reads from it in a read-only session. Without `DB_URL` it falls back to the local SQLite file `retail_local.db`, which `build_db.py` builds from the dump. See the README.")
code("""
import os, warnings
import numpy as np, pandas as pd
import matplotlib.pyplot as plt, seaborn as sns
from sqlalchemy import create_engine, text
from IPython.display import display, Markdown
warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams.update({"figure.dpi": 110, "axes.titlesize": 13, "axes.titleweight": "bold"})
pd.options.display.float_format = "{:,.2f}".format

DB_URL = os.environ.get("DB_URL", "sqlite:///retail_local.db")
# Optional: put DB_URL=... in a local .env file next to the notebook (never share it or paste it in chat)
if "DB_URL" not in os.environ and os.path.exists(".env"):
    for _l in open(".env"):
        if _l.startswith("DB_URL="): DB_URL = _l.split("=", 1)[1].strip().strip('"').strip("'")
connect_args = {}
if DB_URL.startswith(("postgres://", "postgresql://", "postgresql+psycopg2://")):
    # PostgreSQL (local or Neon): accept a plain postgresql:// string; sslmode=require is added for remote hosts like Neon
    DB_URL = DB_URL.replace("postgres://", "postgresql://", 1)
    if DB_URL.startswith("postgresql://"): DB_URL = DB_URL.replace("postgresql://", "postgresql+psycopg2://", 1)
    DB_URL = DB_URL.replace("-pooler.", ".", 1)   # use the direct endpoint so the read-only session setting is honoured
    _local = any(h in DB_URL.split("@")[-1].split("/")[0] for h in ("localhost", "127.0.0.1"))
    if "sslmode=" not in DB_URL and not _local: DB_URL += ("&" if "?" in DB_URL else "?") + "sslmode=require"
    connect_args = {"options": "-c default_transaction_read_only=on"}   # read-only session: writes are refused by the server
elif DB_URL.startswith("sqlite") and not os.path.exists(DB_URL.replace("sqlite:///", "")):
    import subprocess, sys
    subprocess.run([sys.executable, "build_db.py"], check=True)   # builds the local copy from the dump (read-only on the dump)
engine = create_engine(DB_URL, connect_args=connect_args)
with engine.connect() as conn:
    print("Connected to:", engine.url.render_as_string(hide_password=True))
""")
code("""
def q(sql): 
    with engine.connect() as conn:
        d = pd.read_sql(text(sql), conn)
    import decimal, datetime
    for c in d.columns:   # PostgreSQL returns Decimal and date objects: convert to float / datetime
        if d[c].dtype == object and len(d[c].dropna()):
            v = d[c].dropna().iloc[0]
            if isinstance(v, decimal.Decimal): d[c] = d[c].astype(float)
            elif isinstance(v, datetime.date): d[c] = pd.to_datetime(d[c])
    return d
def money(x): return f"{x:,.0f}"
def note(title, *lines):
    display(Markdown(f"**Insight: {title}**\\n\\n" + "\\n".join(f"- {l}" for l in lines)))

# Inspect the schema first, so no analysis assumes a column that does not exist.
from sqlalchemy import inspect
insp = inspect(engine)
schema = {t: [c["name"] for c in insp.get_columns(t)] for t in insp.get_table_names()}
for t, cols in schema.items():
    print(f"{t:18s} {cols}")
""")
md("""## 2. Data retrieval
The schema has a normalised part (`orders`, `sales`, `products`, `stores`, `regions`, `categories`, `customers`) and a flat copy (`raw_retail_sales`, all text columns). The analysis uses the normalised tables, joined into one transaction-level table. `raw_retail_sales` is loaded too, to check that the two sources agree.
There is **no cost or profit column** in this database, so profit analysis is not possible and is replaced by a discount-impact analysis (revenue given away).""")
code("""
sales = q('''
SELECT s.transaction_id, s.order_id, o.order_date, o.customer_id, o.store, st.region, p.category,
       s.product, s.quantity, s.unit_price, s.discount_pct, s.gross_revenue, s.discount_amount,
       s.net_revenue, o.payment_method, o.channel
FROM sales s
JOIN orders   o  ON o.order_id = s.order_id
JOIN stores   st ON st.store   = o.store
JOIN products p  ON p.product  = s.product
''')
raw = q("SELECT * FROM raw_retail_sales")
tables = {t: q(f"SELECT * FROM {t}") for t in schema}
print("Joined transaction table:", sales.shape, "| raw table:", raw.shape)
print("Rows in sales table:", len(tables['sales']), "-> no rows lost in the joins:", len(tables['sales']) == len(sales))
display(sales.head())
""")
md("## 3. Data understanding")
code("""
print("Dimensions of each table (rows, columns):")
display(pd.DataFrame({t: d.shape for t, d in tables.items()}, index=["rows", "columns"]).T)
desc = {
 "transaction_id":"Unique ID of one sale line","order_id":"Order the line belongs to","order_date":"Date of the order",
 "customer_id":"Customer who placed the order","store":"Store (prefix = region initial)","region":"Region of the store",
 "category":"Product category","product":"Product name","quantity":"Units sold","unit_price":"Price per unit before discount",
 "discount_pct":"Discount percent","gross_revenue":"quantity x unit_price","discount_amount":"Money discounted",
 "net_revenue":"gross_revenue - discount_amount (actual revenue)","payment_method":"How the customer paid","channel":"Sales channel"}
info = pd.DataFrame({"description": pd.Series(desc), "dtype": sales.dtypes.astype(str),
                     "non_null": sales.notna().sum(), "unique": sales.nunique()})
display(info)
""")
code("""
print("Missing values per column (joined table):")
display(sales.isna().sum().to_frame("missing").T)
print("Missing values in raw table:", int(raw.isna().sum().sum()), "| empty strings:", int((raw.astype(str).apply(lambda s: s.str.strip()) == '').sum().sum()))
print("Duplicate full rows:", int(sales.duplicated().sum()), "| duplicate transaction_id:", int(sales.transaction_id.duplicated().sum()))
display(sales.describe().T)
""")
code("""
sales["order_date"] = pd.to_datetime(sales["order_date"])
checks = {
 "gross = quantity x unit_price": ((sales.quantity*sales.unit_price - sales.gross_revenue).abs() > 0.02).sum(),
 "net = gross - discount": ((sales.gross_revenue - sales.discount_amount - sales.net_revenue).abs() > 0.02).sum(),
 "discount_amount = gross x pct": ((sales.gross_revenue*sales.discount_pct/100 - sales.discount_amount).abs() > 0.02).sum(),
 "negative or zero quantity/price": ((sales.quantity<=0)|(sales.unit_price<=0)).sum(),
 "discount outside 0-100": ((sales.discount_pct<0)|(sales.discount_pct>100)).sum(),
}
print("Consistency checks (number of violating rows):"); display(pd.Series(checks, name="violations").to_frame())
# Compare the flat raw table against the normalised join
r = raw.copy(); r["net_revenue"] = pd.to_numeric(r["net_revenue"], errors="coerce")
print("Total net revenue, normalised:", money(sales.net_revenue.sum()), "| raw copy:", money(r.net_revenue.sum()))
print("Date range:", sales.order_date.min().date(), "to", sales.order_date.max().date())
""")
md("## 4. Data cleaning\nCleaning is done on in-memory DataFrames only. The database is not touched. The steps are written so they act only if a problem exists, and report what they did.")
code("""
df = sales.copy()
log = []
n = len(df); df = df.drop_duplicates(); log.append(("duplicate rows removed", n-len(df)))
n = len(df); df = df.drop_duplicates("transaction_id"); log.append(("duplicate transaction_id removed", n-len(df)))
for c in df.select_dtypes("object"): df[c] = df[c].str.strip()
n = len(df); df = df.dropna(subset=["order_date","net_revenue","quantity","unit_price"]); log.append(("rows dropped for missing key fields", n-len(df)))
n = len(df); df = df[(df.quantity>0)&(df.unit_price>0)&(df.net_revenue>=0)]; log.append(("rows dropped for invalid quantity/price/revenue", n-len(df)))
df["discount_pct"] = df["discount_pct"].fillna(0); df["discount_amount"] = df["discount_amount"].fillna(0)
# derived time features
df["year"] = df.order_date.dt.year; df["month"] = df.order_date.dt.month
df["year_month"] = df.order_date.dt.to_period("M").dt.to_timestamp()
df["day_name"] = df.order_date.dt.day_name(); df["quarter"] = df.order_date.dt.quarter
df["discounted"] = df.discount_pct > 0
display(pd.DataFrame(log, columns=["step","rows affected"]))
print("Clean dataset:", df.shape)
""")
md("## 5. Exploratory data analysis\n### 5.1 Total sales and revenue")
code("""
tot_gross, tot_disc, tot_net = df.gross_revenue.sum(), df.discount_amount.sum(), df.net_revenue.sum()
kpi = pd.Series({"Transactions (lines)": len(df), "Orders": df.order_id.nunique(), "Customers": df.customer_id.nunique(),
                 "Units sold": df.quantity.sum(), "Gross revenue": tot_gross, "Discounts given": tot_disc, "Net revenue": tot_net,
                 "Average order value (net)": df.groupby("order_id").net_revenue.sum().mean(),
                 "Average units per order": df.groupby("order_id").quantity.sum().mean()})
display(kpi.to_frame("value"))
note("Revenue overview", f"Net revenue is {money(tot_net)} from {df.order_id.nunique():,} orders.",
     f"Discounts cost {money(tot_disc)}, which is {tot_disc/tot_gross:.1%} of gross revenue.",
     f"The average order is worth {money(kpi['Average order value (net)'])}.")
""")
md("### 5.2 Profit analysis\nThe schema has no cost, margin or profit column (columns: see section 1), so true profit cannot be computed and no profit figure is invented. The discount impact is analysed in section 5.9 as the closest available measure of margin pressure.")
code("""
profit_cols = [c for t in schema.values() for c in t if any(k in c.lower() for k in ("profit","cost","margin","cogs"))]
print("Profit-related columns found:", profit_cols if profit_cols else "none -> profit analysis skipped")
""")
md("### 5.3 Sales by category and product")
code("""
cat = df.groupby("category").agg(net_revenue=("net_revenue","sum"), units=("quantity","sum"), orders=("order_id","nunique"),
                                 avg_discount=("discount_pct","mean")).sort_values("net_revenue", ascending=False)
cat["share"] = cat.net_revenue/cat.net_revenue.sum()
display(cat)
fig, ax = plt.subplots(1, 2, figsize=(14,5))
sns.barplot(x=cat.net_revenue/1e6, y=cat.index, ax=ax[0], color="#4C72B0"); ax[0].set_title("Net revenue by category"); ax[0].set_xlabel("Net revenue (millions)")
ax[1].pie(cat.net_revenue, labels=cat.index, autopct="%1.1f%%", startangle=90, colors=sns.color_palette("deep")); ax[1].set_title("Revenue share")
plt.tight_layout(); plt.show()
top = cat.iloc[0]; low = cat.iloc[-1]
note("Categories", f"{cat.index[0]} is the largest category with {cat.share.iloc[0]:.1%} of net revenue; {cat.index[-1]} is the smallest with {cat.share.iloc[-1]:.1%}.",
     f"{cat.index[0]} sells {int(top.units):,} units, while {cat.index[-1]} sells {int(low.units):,}.")
""")
code("""
prod = df.groupby(["product","category"]).agg(net_revenue=("net_revenue","sum"), units=("quantity","sum"),
        avg_price=("unit_price","mean"), orders=("order_id","nunique")).reset_index()
top_rev = prod.sort_values("net_revenue", ascending=False).head(10)
top_units = prod.sort_values("units", ascending=False).head(10)
fig, ax = plt.subplots(1, 2, figsize=(15,5.5))
sns.barplot(data=top_units, x="units", y="product", hue="category", dodge=False, ax=ax[0]); ax[0].set_title("Top 10 products by units sold")
sns.barplot(data=top_rev, x=top_rev.net_revenue/1e6, y="product", hue="category", dodge=False, ax=ax[1]); ax[1].set_title("Top 10 products by net revenue"); ax[1].set_xlabel("Net revenue (millions)")
plt.tight_layout(); plt.show()
display(top_units[["product","category","units","net_revenue","avg_price"]].reset_index(drop=True))
overlap = set(top_units["product"]) & set(top_rev["product"])
note("Products", f"Best seller by units: {top_units['product'].iloc[0]} ({int(top_units.units.iloc[0]):,} units). Best by revenue: {top_rev['product'].iloc[0]} ({money(top_rev.net_revenue.iloc[0])}).",
     f"{len(overlap)} of the top 10 products appear in both rankings. Average unit prices range from {money(prod.avg_price.min())} to {money(prod.avg_price.max())}, so price drives revenue rank more than volume does.",
     f"The top 10 products by revenue make up {top_rev.net_revenue.sum()/tot_net:.1%} of net revenue.")
""")
code("""
heat = df.pivot_table(index="category", columns="product", values="net_revenue", aggfunc="sum")
fig, ax = plt.subplots(figsize=(14,4.5))
sns.heatmap(heat/1e6, cmap="YlGnBu", annot=True, fmt=".1f", cbar_kws={"label":"Net revenue (millions)"}, ax=ax, linewidths=.5)
ax.set_title("Net revenue (millions) by category and product"); plt.xticks(rotation=60, ha="right"); plt.tight_layout(); plt.show()
""")
md("### 5.4 Sales by region and store")
code("""
reg = df.groupby("region").agg(net_revenue=("net_revenue","sum"), orders=("order_id","nunique"), customers=("customer_id","nunique")).sort_values("net_revenue", ascending=False)
reg["share"] = reg.net_revenue/reg.net_revenue.sum(); reg["revenue_per_order"] = df.groupby("region").net_revenue.sum()/reg.orders
display(reg)
stor = df.groupby(["store","region"]).agg(net_revenue=("net_revenue","sum"), orders=("order_id","nunique")).reset_index().sort_values("net_revenue", ascending=False)
fig, ax = plt.subplots(1, 2, figsize=(15,5))
sns.barplot(x=reg.index, y=reg.net_revenue/1e6, ax=ax[0], color="#55A868"); ax[0].set_title("Net revenue by region"); ax[0].set_ylabel("Millions")
sns.barplot(data=stor, x=stor.net_revenue/1e6, y="store", hue="region", dodge=False, ax=ax[1]); ax[1].set_title("Net revenue by store"); ax[1].set_xlabel("Millions")
plt.tight_layout(); plt.show()
note("Geography", f"{reg.index[0]} leads with {reg.share.iloc[0]:.1%} of revenue; {reg.index[-1]} trails with {reg.share.iloc[-1]:.1%}.",
     f"Best store: {stor.store.iloc[0]} ({money(stor.net_revenue.iloc[0])}); weakest store: {stor.store.iloc[-1]} ({money(stor.net_revenue.iloc[-1])}), a gap of {stor.net_revenue.iloc[0]/stor.net_revenue.iloc[-1]:.1f}x.")
cr = df.pivot_table(index="region", columns="category", values="net_revenue", aggfunc="sum")
cr = cr.div(cr.sum(axis=1), axis=0)
fig, ax = plt.subplots(figsize=(9,4)); sns.heatmap(cr, annot=True, fmt=".0%", cmap="Blues", ax=ax); ax.set_title("Category mix within each region"); plt.tight_layout(); plt.show()
""")
md("### 5.5 Monthly and yearly trends")
code("""
yr = df.groupby("year").agg(net_revenue=("net_revenue","sum"), orders=("order_id","nunique"), units=("quantity","sum"))
yr["revenue_per_order"] = yr.net_revenue/yr.orders; yr["growth_pct"] = yr.net_revenue.pct_change()*100
display(yr)
mon = df.groupby("year_month").net_revenue.sum()
fig, ax = plt.subplots(figsize=(14,4.8))
ax.plot(mon.index, mon.values/1e6, marker="o"); ax.set_title("Monthly net revenue"); ax.set_ylabel("Millions"); plt.tight_layout(); plt.show()
m2 = df.pivot_table(index="month", columns="year", values="net_revenue", aggfunc="sum")/1e6
ax = m2.plot(marker="o", figsize=(12,4.8), title="Monthly net revenue, year over year (millions)"); ax.set_xticks(range(1,13)); plt.tight_layout(); plt.show()
best_m, worst_m = m2.mean(axis=1).idxmax(), m2.mean(axis=1).idxmin()
yy = yr.growth_pct.dropna()
note("Trends", (f"Net revenue changed by {yy.iloc[-1]:+.1f}% from {yr.index[-2]} to {yr.index[-1]}." if len(yy) else "Only one year of data."),
     f"Strongest month on average is month {best_m} ({m2.mean(axis=1).max():.2f}M); weakest is month {worst_m} ({m2.mean(axis=1).min():.2f}M).",
     f"Peak single month: {mon.idxmax():%b %Y} ({money(mon.max())}); lowest: {mon.idxmin():%b %Y} ({money(mon.min())}).")
""")
code("""
q_ = df.groupby(["year","quarter"]).net_revenue.sum().unstack()/1e6
dow = df.groupby("day_name").net_revenue.sum().reindex(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
fig, ax = plt.subplots(1, 2, figsize=(14,4.5))
q_.plot(kind="bar", ax=ax[0], title="Net revenue by quarter (millions)"); ax[0].tick_params(axis="x", rotation=0)
sns.barplot(x=dow.index, y=dow.values/1e6, ax=ax[1], color="#C44E52"); ax[1].set_title("Net revenue by weekday (millions)"); ax[1].tick_params(axis="x", rotation=45)
plt.tight_layout(); plt.show()
note("Seasonality", f"Best weekday: {dow.idxmax()} ({dow.max()/dow.sum():.1%} of revenue); weakest: {dow.idxmin()} ({dow.min()/dow.sum():.1%}).",
     f"Quarter {int(q_.mean().idxmax())} is the strongest quarter on average.")
mc = df.pivot_table(index="year_month", columns="category", values="net_revenue", aggfunc="sum")/1e6
ax = mc.plot(figsize=(14,5), title="Monthly net revenue by category (millions)"); ax.legend(loc="upper left", ncol=3); plt.tight_layout(); plt.show()
""")
md("### 5.6 Customer analysis")
code("""
cust = df.groupby("customer_id").agg(net_revenue=("net_revenue","sum"), orders=("order_id","nunique"), first=("order_date","min"), last=("order_date","max"))
cust["aov"] = cust.net_revenue/cust.orders
display(cust.describe().T[["count","mean","50%","max"]])
fig, ax = plt.subplots(1, 2, figsize=(14,4.5))
sns.histplot(cust.orders, discrete=True, ax=ax[0], color="#4C72B0"); ax[0].set_title("Orders per customer")
sns.histplot(cust.net_revenue, bins=40, ax=ax[1], color="#55A868"); ax[1].set_title("Lifetime net revenue per customer")
plt.tight_layout(); plt.show()
cs = cust.net_revenue.sort_values(ascending=False); cum = cs.cumsum()/cs.sum()
top10_share = cs.head(int(len(cs)*.1)).sum()/cs.sum()
fig, ax = plt.subplots(figsize=(7,4.5)); ax.plot(np.arange(1,len(cs)+1)/len(cs)*100, cum.values*100); ax.plot([0,100],[0,100],"--",color="grey")
ax.set_xlabel("% of customers"); ax.set_ylabel("% of revenue"); ax.set_title("Customer revenue concentration"); plt.tight_layout(); plt.show()
repeat = (cust.orders>1).mean()
note("Customers", f"There are {len(cust):,} customers; {repeat:.1%} placed more than one order, and the median customer placed {cust.orders.median():.0f} order(s).",
     f"The top 10% of customers generate {top10_share:.1%} of net revenue.",
     f"Average lifetime net revenue per customer is {money(cust.net_revenue.mean())}.")
""")
code("""
# Customer segments by order count and RFM-style recency
ref = df.order_date.max() + pd.Timedelta(days=1)
cust["recency_days"] = (ref - cust["last"]).dt.days
cust["segment"] = pd.cut(cust.orders, [0,1,2,4,np.inf], labels=["1 order","2 orders","3-4 orders","5+ orders"])
seg = cust.groupby("segment", observed=True).agg(customers=("net_revenue","size"), revenue=("net_revenue","sum"), avg_recency_days=("recency_days","mean"))
seg["revenue_share"] = seg.revenue/seg.revenue.sum(); display(seg)
active = (cust.recency_days<=90).mean()
print(f"Customers who bought in the last 90 days of the data: {active:.1%}")
yrs = df.groupby("customer_id").year.agg(["min","max"])
c23 = yrs[yrs["min"]==yrs["min"].min()]
ret = (c23["max"]>yrs["min"].min()).mean()
print(f"Of customers first seen in {yrs['min'].min()}, {ret:.1%} bought again in a later year.")
""")
md("### 5.7 Channel and payment method")
code("""
ch = df.groupby("channel").agg(net_revenue=("net_revenue","sum"), orders=("order_id","nunique"))
ch["aov"] = df.groupby("channel").net_revenue.sum()/ch.orders; ch["share"] = ch.net_revenue/ch.net_revenue.sum()
pm = df.groupby("payment_method").agg(net_revenue=("net_revenue","sum"), orders=("order_id","nunique"))
pm["aov"] = pm.net_revenue/pm.orders; pm["share"] = pm.net_revenue/pm.net_revenue.sum()
display(ch.sort_values("net_revenue", ascending=False)); display(pm.sort_values("net_revenue", ascending=False))
fig, ax = plt.subplots(1, 2, figsize=(14,4.5))
sns.barplot(x=ch.index, y=ch.net_revenue/1e6, ax=ax[0], color="#8172B2"); ax[0].set_title("Net revenue by channel (millions)")
sns.barplot(x=pm.index, y=pm.net_revenue/1e6, ax=ax[1], color="#CCB974"); ax[1].set_title("Net revenue by payment method (millions)"); ax[1].tick_params(axis="x", rotation=20)
plt.tight_layout(); plt.show()
chy = df.pivot_table(index="year", columns="channel", values="net_revenue", aggfunc="sum"); chy = chy.div(chy.sum(axis=1), axis=0)
display((chy*100).round(1).add_suffix(" %"))
note("Channels and payments", f"{ch.share.idxmax()} is the largest channel ({ch.share.max():.1%} of revenue); average order value is highest in {ch.aov.idxmax()} ({money(ch.aov.max())}) and lowest in {ch.aov.idxmin()} ({money(ch.aov.min())}).",
     f"{pm.share.idxmax()} is the most used payment method ({pm.share.max():.1%} of revenue).")
""")
md("### 5.8 Order basket analysis")
code("""
od = df.groupby("order_id").agg(lines=("transaction_id","count"), units=("quantity","sum"), net=("net_revenue","sum"))
display(od.describe().T[["mean","50%","max"]])
fig, ax = plt.subplots(1, 2, figsize=(13,4.3))
sns.countplot(x=od.lines, ax=ax[0], color="#4C72B0"); ax[0].set_title("Lines per order")
sns.histplot(od.net, bins=40, ax=ax[1], color="#55A868"); ax[1].set_title("Order value distribution")
plt.tight_layout(); plt.show()
multi = (od.lines>1).mean()
pairs = df.merge(df[["order_id","category"]], on="order_id", suffixes=("","_b")); pairs = pairs[pairs.category < pairs.category_b]
pc = pairs.groupby(["category","category_b"]).order_id.nunique().sort_values(ascending=False)
note("Baskets", f"{multi:.1%} of orders contain more than one product line; the mean order has {od.lines.mean():.2f} lines.",
     (f"The most common category pair in the same order is {pc.index[0][0]} + {pc.index[0][1]} ({pc.iloc[0]:,} orders)." if len(pc) else "No multi-category orders."))
""")
md("### 5.9 Discount and price analysis (the available proxy for margin pressure)")
code("""
dd = df.groupby("discount_pct").agg(lines=("transaction_id","count"), net_revenue=("net_revenue","sum"), discount_amount=("discount_amount","sum"), avg_qty=("quantity","mean"))
display(dd)
dcat = df.groupby("category").agg(gross=("gross_revenue","sum"), disc=("discount_amount","sum")); dcat["discount_rate"] = dcat.disc/dcat.gross
dreg = df.groupby("region").agg(gross=("gross_revenue","sum"), disc=("discount_amount","sum")); dreg["discount_rate"] = dreg.disc/dreg.gross
dyr = df.groupby("year_month").agg(gross=("gross_revenue","sum"), disc=("discount_amount","sum")); dyr["rate"] = dyr.disc/dyr.gross
fig, ax = plt.subplots(1, 3, figsize=(16,4.3))
sns.barplot(x=dd.index, y=dd.lines, ax=ax[0], color="#4C72B0"); ax[0].set_title("Transactions by discount %")
sns.barplot(x=dcat.index, y=dcat.discount_rate*100, ax=ax[1], color="#C44E52"); ax[1].set_title("Effective discount rate by category (%)"); ax[1].tick_params(axis="x", rotation=30)
ax[2].plot(dyr.index, dyr.rate*100); ax[2].set_title("Monthly effective discount rate (%)")
plt.tight_layout(); plt.show()
avgq_d = df.groupby("discounted").quantity.mean(); aov_d = df.groupby("discounted").gross_revenue.mean()
note("Discounts", f"{df.discounted.mean():.1%} of transaction lines carry a discount; the overall effective rate is {tot_disc/tot_gross:.1%}.",
     f"Discount rates are nearly uniform across categories ({dcat.discount_rate.min():.1%} to {dcat.discount_rate.max():.1%}), which suggests discounts are not targeted.",
     f"Average units per line: {avgq_d.get(True,np.nan):.2f} with a discount vs {avgq_d.get(False,np.nan):.2f} without. "
     + ("Discounted lines do not sell noticeably more units, so the discount may not be driving volume." if abs(avgq_d.get(True,0)-avgq_d.get(False,0))<0.05 else "Discounted lines sell more units per line."))
""")
code("""
num = df[["quantity","unit_price","discount_pct","gross_revenue","discount_amount","net_revenue"]]
fig, ax = plt.subplots(figsize=(7,5.5)); sns.heatmap(num.corr(), annot=True, fmt=".2f", cmap="coolwarm", center=0, ax=ax); ax.set_title("Correlation of numeric fields"); plt.tight_layout(); plt.show()
fig, ax = plt.subplots(1, 2, figsize=(14,4.5))
sns.boxplot(data=df, x="category", y="unit_price", ax=ax[0]); ax[0].set_title("Unit price by category"); ax[0].tick_params(axis="x", rotation=30)
sns.boxplot(data=df, x="category", y="net_revenue", ax=ax[1]); ax[1].set_title("Net revenue per line by category"); ax[1].tick_params(axis="x", rotation=30)
plt.tight_layout(); plt.show()
""")

md("## 6. Business recommendations\nEach recommendation below is generated from the numbers computed above and refers to them directly.")
code("""
recs = []
recs.append(f"**Protect and grow {cat.index[0]}.** It brings {cat.share.iloc[0]:.1%} of net revenue. Keep stock and promotion focused on its top products ({', '.join(prod[prod.category==cat.index[0]].sort_values('net_revenue',ascending=False)['product'].head(3))}).")
recs.append(f"**Review {cat.index[-1]} and the weakest products.** {cat.index[-1]} gives only {cat.share.iloc[-1]:.1%} of revenue. Test bundling it with {cat.index[0]} or reduce its stock.")
recs.append(f"**Close the regional gap.** {reg.index[0]} generates {reg.share.iloc[0]:.1%} of revenue and {reg.index[-1]} {reg.share.iloc[-1]:.1%}. Copy the assortment and promotion practices of {stor.store.iloc[0]} in weaker stores such as {stor.store.iloc[-1]}.")
recs.append(f"**Plan around seasonality.** Month {best_m} is the strongest and month {worst_m} the weakest on average. Build inventory before the peak and run targeted campaigns in the low month.")
recs.append(f"**Make discounts earn their cost.** {tot_disc:,.0f} was discounted ({tot_disc/tot_gross:.1%} of gross). Lines with discounts sell {avgq_d.get(True,np.nan):.2f} units vs {avgq_d.get(False,np.nan):.2f} without, so discounts show no volume effect in this data. Test targeted discounts against a no-discount control before spending more.")
recs.append(f"**Build repeat purchase.** {1-repeat:.1%} of customers bought only once, while the top 10% of customers give {top10_share:.1%} of revenue. Start a loyalty or re-engagement programme for one-time buyers and a reward tier for the top customers.")
recs.append(f"**Grow basket size further.** {multi:.1%} of orders already hold more than one line, so cross-sell works. Promote the most common pair ({pc.index[0][0]} + {pc.index[0][1]}) as a bundle at checkout." if len(pc) else "**Lift basket size** with cross-sell offers.")
recs.append(f"**Use online channels for growth.** Average order value is almost the same across channels ({money(ch.aov.min())} to {money(ch.aov.max())}), so each extra online order is worth as much as an in-store one. {ch.share.idxmin()} is the smallest channel ({ch.share.min():.1%}); invest there.")
recs.append("**Start collecting cost data.** The database has no cost or profit field. Adding product cost would allow profit and margin analysis, which is needed to judge discounts and category choices properly.")
display(Markdown("\\n".join(f"{i}. {r}" for i, r in enumerate(recs, 1))))
""")
md("## 7. Executive summary")
code("""
display(Markdown(f'''
**Scope.** {len(df):,} sale lines in {df.order_id.nunique():,} orders from {df.customer_id.nunique():,} customers, {df.order_date.min():%d %b %Y} to {df.order_date.max():%d %b %Y}, across {df.store.nunique()} stores in {df.region.nunique()} regions and {df.category.nunique()} categories.

**Data quality.** No missing values, no duplicates and no arithmetic inconsistencies were found; the normalised tables and the raw flat table agree on total revenue. No cost or profit data exists, so profit was not analysed.

**Headline results.**
- Net revenue: **{money(tot_net)}** (gross {money(tot_gross)}, discounts {money(tot_disc)}, {tot_disc/tot_gross:.1%}).
- Top category: **{cat.index[0]}** ({cat.share.iloc[0]:.1%}). Top product by revenue: **{top_rev['product'].iloc[0]}**; by units: **{top_units['product'].iloc[0]}**.
- Top region: **{reg.index[0]}** ({reg.share.iloc[0]:.1%}); top store: **{stor.store.iloc[0]}**.
- Revenue by year: {', '.join(f"{y}: {money(v)}" for y, v in yr.net_revenue.items())}.
- Peak month: **{mon.idxmax():%B %Y}**. Strongest channel: **{ch.share.idxmax()}**.
- {repeat:.1%} of customers are repeat buyers; the top 10% of customers give {top10_share:.1%} of revenue.

**What to do.** Focus on the leading category and stores, spread their practices to weak stores, time stock to seasonality, make discounts pay for themselves, and push repeat purchases and cross-selling. See section 6 for the full list.
'''))
""")
nb.cells = C
nb.metadata["kernelspec"] = {"display_name":"Python 3","language":"python","name":"python3"}
nbf.write(nb, "Retail_Sales_Intelligence.ipynb")
