"""Local ETL alternative for Part 3. Does not create BigQuery jobs."""
from pathlib import Path
import sqlite3, json
import pandas as pd
root=Path(__file__).resolve().parent
out=root/"Remaining_Work"/"part3"
out.mkdir(parents=True,exist_ok=True)
source=pd.read_csv(root/"candidate_global_superstore.csv").drop_duplicates().reset_index(drop=True)
source["line_id"]=source.index
source["order_date"]=pd.to_datetime(source["Order Date"],format="%m/%d/%Y",errors="coerce").dt.strftime("%Y-%m-%d")
source["category"]=source.Category.str.strip()
source["quantity"]=pd.to_numeric(source.Quantity,errors="coerce")
source["sales"]=pd.to_numeric(source.Sales,errors="coerce")
source["load_date"]=pd.Timestamp.now(tz="UTC").isoformat()
fact=source[["line_id","Order ID","Product ID","Customer ID","order_date","quantity","sales","load_date"]]
products=source[["Product ID","category","Sub-Category"]].drop_duplicates("Product ID")
customers=source[["Customer ID","Segment","Country"]].drop_duplicates("Customer ID")
db=sqlite3.connect(out/"local_warehouse.sqlite")
def load(f):
    f.to_sql("fact_orders",db,if_exists="replace",index=False)
    products.to_sql("dim_product",db,if_exists="replace",index=False)
    customers.to_sql("dim_customer",db,if_exists="replace",index=False)
load(fact); load(fact)
n=db.execute("SELECT COUNT(*) FROM fact_orders").fetchone()[0]
assert n==len(fact)
changed=fact.copy()
changed.loc[0,"quantity"]+=1
load(changed)
quantity=db.execute("SELECT quantity FROM fact_orders WHERE line_id=0").fetchone()[0]
assert quantity==changed.loc[0,"quantity"]
load(fact)
result={"source_rows":len(fact),"rows_after_two_loads":n,"changed_quantity_verified":True,
        "product_rows":len(products),"customer_rows":len(customers),
        "scope":"SQLite local replacement load; no BigQuery jobs"}
(out/"etl_results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
db.close()
