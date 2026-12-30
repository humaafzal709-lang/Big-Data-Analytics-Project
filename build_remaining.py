"""Local reproducible analytics for Parts 2–6. Spark/cloud demonstrations remain separate."""
from pathlib import Path
import json, sqlite3, shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from sklearn.model_selection import GroupShuffleSplit, GroupKFold, GridSearchCV
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression, LogisticRegression, ElasticNet
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score, accuracy_score, f1_score
import joblib

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Remaining_Work"
for name in ["part2", "part3", "part4", "part5", "part6", "part7", "part8"]:
    (OUT / name).mkdir(parents=True, exist_ok=True)
def save_json(obj, path):
    path.write_text(json.dumps(obj, indent=2, default=str), encoding="utf-8")
def save(df, path):
    df.to_csv(path, index=False)
orders = pd.read_csv(ROOT / "candidate_global_superstore.csv", dtype={"Postal Code": "string"})
returns = pd.read_csv(ROOT / "tmp/Returns.csv")
people = pd.read_csv(ROOT / "tmp/People.csv")
orders["date"] = pd.to_datetime(orders["Order Date"], format="%m/%d/%Y", errors="coerce")
df = orders.drop_duplicates().copy()
df = df.merge(returns.drop_duplicates("Order ID"), on="Order ID", how="left", validate="many_to_one")
df["returned"] = df["Returned"].eq("Yes").astype(int)
df["month"] = df["date"].dt.to_period("M").astype(str)
df["year"] = df["date"].dt.year
df["month_num"] = df["date"].dt.month
p = OUT / "part2"
# Delimiters are reserved for these generated composite fields.
split = df[["Category", "Sub-Category", "City", "State", "Country"]].head(5).copy()
split["type_combined"] = split["Category"] + "**" + split["Sub-Category"]
split["location_combined"] = split["City"] + "**" + split["State"] + "**" + split["Country"]
split["dummy_email"] = [f"customer-{i}@example.invalid" for i in range(len(split))]
split[["type_category", "type_subcategory"]] = split["type_combined"].str.split("**", regex=False, expand=True)
split[["email_user", "email_domain"]] = split["dummy_email"].str.split("@", regex=False, expand=True)
split[["email_prefix", "email_number"]] = split["email_user"].str.split("-", n=1, expand=True)
split[["loc_city", "loc_state", "loc_country"]] = split["location_combined"].str.split("**", regex=False, expand=True)
save(split, p / "2_1_splits.csv")
for label, group in [("place", ["Country"]), ("category", ["Category"]), ("month", ["month"])]:
    result = df.groupby(group, dropna=False).agg(rows=("Sales","size"), sales=("Sales","sum"), average=("Sales","mean"), units=("Quantity","sum"), profit=("Profit","sum")).reset_index()
    save(result, p / f"2_2_{label}.csv")
pv = pd.pivot_table(df, index="year", columns="Category", values="Sales", aggfunc="sum")
pv.to_csv(p / "2_3_pivot.csv")
pv[["Furniture"]].to_csv(p / "2_3_limited.csv")
pv.fillna(0).to_csv(p / "2_3_zero.csv")
pv.div(pv.sum(axis=1), axis=0).mul(100).to_csv(p / "2_3_percent.csv")
pd.pivot_table(df, index="year", columns="Category", values=["Sales","Quantity"], aggfunc=["sum","mean"]).to_csv(p / "2_3_multi.csv")
pd.crosstab(df["Category"], df["Segment"]).to_csv(p / "2_3_crosstab.csv")
pd.crosstab(df["Market"], df["returned"], normalize="index").to_csv(p / "2_3_crosstab_percent.csv")
def initial(s): return str(s).strip()[:1].upper() if pd.notna(s) else ""
def tag(s): return "priority" if pd.notna(s) and s >= 500 else "standard"
def band(s): return "missing" if pd.isna(s) else "low" if s < 100 else "medium" if s < 500 else "high"
def normalize(s): return " ".join(str(s).lower().split()) if pd.notna(s) else ""
udf = df[["Category","Sales"]].head(10).copy()
udf["initial"] = udf.Category.map(initial)
udf["tag"] = udf.Sales.map(tag)
udf["band"] = udf.Sales.map(band)
udf["normalized"] = udf.Category.map(normalize)
save(udf, p / "2_4_udfs.csv")
con = sqlite3.connect(p / "analysis.sqlite")
sql_df = df.rename(columns={"Order ID":"order_id", "Category":"category", "Sales":"sales", "Quantity":"quantity", "Country":"country"})
sql_df[["order_id","category","sales","quantity","country","year","month","returned"]].to_sql("orders",con,if_exists="replace",index=False)
returns.rename(columns={"Order ID":"order_id","Returned":"returned"}).to_sql("returns",con,if_exists="replace",index=False)
queries = {
 "select_filter": "SELECT category, sales FROM orders WHERE sales > 500 ORDER BY sales DESC LIMIT 20",
 "case": "SELECT CASE WHEN sales >= 500 THEN 'high' ELSE 'standard' END AS band, COUNT(*) AS rows FROM orders GROUP BY band",
 "subquery": "SELECT category, AVG(sales) AS avg_sales FROM orders WHERE sales > (SELECT AVG(sales) FROM orders) GROUP BY category",
 "having": "SELECT country, SUM(sales) AS sales FROM orders GROUP BY country HAVING SUM(sales)>100000 ORDER BY sales DESC",
 "windows": """WITH a AS (SELECT year, category, SUM(sales) AS sales FROM orders GROUP BY year,category)
 SELECT *, RANK() OVER (ORDER BY sales DESC) AS rank_all,
 RANK() OVER (PARTITION BY year ORDER BY sales DESC) AS rank_year,
 DENSE_RANK() OVER (ORDER BY sales DESC) AS dense_rank,
 ROW_NUMBER() OVER (ORDER BY year,category) AS row_num,
 SUM(sales) OVER (ORDER BY year,category ROWS UNBOUNDED PRECEDING) AS running_all,
 SUM(sales) OVER (PARTITION BY category ORDER BY year ROWS UNBOUNDED PRECEDING) AS running_category,
 LAG(sales) OVER (PARTITION BY category ORDER BY year) AS previous_sales,
 LEAD(sales) OVER (PARTITION BY category ORDER BY year) AS next_sales FROM a"""
}
for name, query in queries.items():
    save(pd.read_sql_query(query,con),p / f"2_sql_{name}.csv")
(p / "queries.sql").write_text("\n\n".join(q+";" for q in queries.values()),encoding="utf-8")
left = df[["Order ID","Category","Sales"]]
right = returns[["Order ID","Returned"]].drop_duplicates("Order ID")
for how in ["inner","left","right","outer"]:
    joined=left.merge(right,on="Order ID",how=how,indicator=True)
    save(joined.groupby("_merge", observed=True).size().rename("rows").reset_index(),p / f"2_join_{how}_counts.csv")
anti=left.merge(right,on="Order ID",how="left",indicator=True)
save(anti[anti["_merge"]=="left_only"].head(20),p / "2_anti_sample.csv")
for how,join in [("inner","JOIN"),("left","LEFT JOIN"),("right","RIGHT JOIN"),("full","FULL OUTER JOIN")]:
    q=f"SELECT COUNT(*) AS rows FROM orders o {join} returns r ON o.order_id=r.order_id"
    save(pd.read_sql_query(q,con),p / f"2_sql_join_{how}.csv")
save(pd.read_sql_query("SELECT COUNT(*) AS rows FROM orders o LEFT JOIN returns r ON o.order_id=r.order_id WHERE r.order_id IS NULL",con),p / "2_sql_join_anti.csv")
con.close()
# Synthetic case-study text is explicitly labelled and is not customer feedback.
case=df.sample(500,random_state=7)[["Order ID","Country","Category","Profit"]].copy()
case["simulated_rating"]=np.where(case.Profit >= 0, 4, 2)
case["simulated_comment"]=np.where(case.Profit >= 0, "  Sample item experience was good.  ", "  Sample item experience was poor.  ")
case["clean_comment"]=case.simulated_comment.str.strip().str.lower().str.replace(r"\s+"," ",regex=True)
case["sentiment_rule"]=np.where(case.simulated_rating>=4,"positive","negative")
case["source"]="synthetic template based on profit; not observed reviews"
save(case,p / "2_8_simulated_case.csv")
sns.set_theme(style="whitegrid")
fig,ax=plt.subplots(figsize=(7,4))
sns.countplot(data=case,x="sentiment_rule",hue="sentiment_rule",legend=False,ax=ax)
ax.set_title("Synthetic case-study sentiment counts")
fig.tight_layout(); fig.savefig(p / "2_9_sentiment.png",dpi=140); plt.close(fig)
counts=case.groupby("Category").size()
fig,ax=plt.subplots(figsize=(6,4)); counts.plot.pie(ax=ax,autopct="%1.1f%%",ylabel="")
ax.set_title("Synthetic sample by category"); fig.tight_layout(); fig.savefig(p / "2_9_category.png",dpi=140); plt.close(fig)
countries=case.groupby("Country").size().reset_index(name="count")
fig=px.choropleth(countries,locations="Country",locationmode="country names",color="count",title="Synthetic sample locations")
fig.write_html(str(p / "2_9_map.html"),include_plotlyjs=True)
save(df.head(1000),p / "2_10_local_sample.csv")
df.head(1000).to_parquet(p / "2_10_local_sample.parquet",index=False)
save_json({"csv_bytes":(p/"2_10_local_sample.csv").stat().st_size,"parquet_bytes":(p/"2_10_local_sample.parquet").stat().st_size,"scope":"local filesystem, 1000 rows"},p/"2_10_sizes.json")
# Part 3 preparation only. No cloud jobs are claimed.
p=OUT/"part3"
save(df[["Order ID","date","Product ID","Customer ID","Quantity","Sales"]].head(500),p/"transactions_500.csv")
save(df[["Product ID","Category","Sub-Category"]].drop_duplicates("Product ID"),p/"product_lookup.csv")
save(df[["Customer ID","Segment","Country"]].drop_duplicates("Customer ID"),p/"customer_lookup.csv")
save(returns,p/"returns.csv"); save(people,p/"people.csv")

# Part 4 uses order-level splits and excludes target-derived fields.
p=OUT/"part4"
features=["Category","Sub-Category","Segment","Market","Region","Ship Mode","Quantity","year","month_num"]
cats=features[:6]; nums=features[6:]
model_df=df.dropna(subset=features+["Sales","Order ID"]).copy()
X=model_df[features]; y=model_df.Sales; yc=model_df.returned
train,test=next(GroupShuffleSplit(n_splits=1,test_size=.2,random_state=7).split(X,groups=model_df["Order ID"]))
def prep():
    return ColumnTransformer([("cat",OneHotEncoder(handle_unknown="ignore",sparse_output=False),cats),("num",StandardScaler(),nums)])
def pipe(est): return Pipeline([("prep",prep()),("model",est)])
reg=pipe(LinearRegression()).fit(X.iloc[train],y.iloc[train])
def regmetrics(m):
    pred=m.predict(X.iloc[test]); truth=y.iloc[test]
    return {"RMSE":float(np.sqrt(mean_squared_error(truth,pred))),"MAE":float(mean_absolute_error(truth,pred)),"R2":float(r2_score(truth,pred))}
cv=GridSearchCV(pipe(ElasticNet(max_iter=3000)),{"model__alpha":[0.01,1.0],"model__l1_ratio":[0.5]},cv=GroupKFold(5),scoring="neg_mean_squared_error",n_jobs=1)
cv.fit(X.iloc[train],y.iloc[train],groups=model_df["Order ID"].iloc[train])
log=pipe(LogisticRegression(max_iter=500,class_weight="balanced")).fit(X.iloc[train],yc.iloc[train])
forest=pipe(RandomForestClassifier(n_estimators=100,max_depth=5,random_state=7,class_weight="balanced",n_jobs=1)).fit(X.iloc[train],yc.iloc[train])
def clsmetrics(m):
    return {name:{"accuracy":float(accuracy_score(yc.iloc[idx],m.predict(X.iloc[idx]))),"f1":float(f1_score(yc.iloc[idx],m.predict(X.iloc[idx]),zero_division=0))} for name,idx in [("train",train),("test",test)]}
metrics={"split":"group by Order ID, 80/20, seed 7","train_rows":len(train),"test_rows":len(test),"regression":regmetrics(reg),"elastic_net":regmetrics(cv.best_estimator_),"best_params":cv.best_params_,"logistic":clsmetrics(log),"forest":clsmetrics(forest)}
save_json(metrics,p/"metrics.json")
for name,m in [("linear",reg),("elastic_net",cv.best_estimator_),("logistic",log),("forest",forest)]:
    joblib.dump(m,p/f"{name}.joblib")
    loaded=joblib.load(p/f"{name}.joblib")
    save_json({"prediction":loaded.predict(X.iloc[test[:1]]).tolist(),"features":X.iloc[test[:1]].to_dict("records")} ,p/f"{name}_example.json")
importance=pd.DataFrame({"feature":forest.named_steps["prep"].get_feature_names_out(),"importance":forest.named_steps["model"].feature_importances_}).sort_values("importance",ascending=False)
save(importance,p/"feature_importance.csv")
fig,ax=plt.subplots(figsize=(8,5)); sns.barplot(data=importance.head(12),y="feature",x="importance",ax=ax)
ax.set_title("Random forest feature importance"); fig.tight_layout(); fig.savefig(p/"feature_importance.png",dpi=140); plt.close(fig)
pred=model_df.iloc[test][["Order ID","Category","Market","Sales","returned"]].copy()
pred["pred_sales"]=reg.predict(X.iloc[test]); pred["pred_return"]=log.predict(X.iloc[test]); pred["forest_return"]=forest.predict(X.iloc[test])
save(pred,p/"test_predictions.csv")

# Part 5 local replay. This is a demonstration of batch arrival and idempotence, not Spark streaming.
p=OUT/"part5"
ordered=df.sort_values(["date","Order ID"]).reset_index(drop=True)
batchdir=p/"incoming"; batchdir.mkdir(exist_ok=True)
for i,indices in enumerate(np.array_split(np.arange(len(ordered)),20)):
    save(ordered.iloc[indices],batchdir/f"batch_{i:02d}.csv")
seen=set(); aggregates=[]; replay=[]
for attempt in range(2):
    for f in sorted(batchdir.glob("*.csv")):
        if f.name in seen: continue
        batch=pd.read_csv(f); batch["date"]=pd.to_datetime(batch["date"])
        batch["window"]=batch["date"].dt.to_period("M").astype(str)
        aggregates.append(batch.groupby(["window","Country"],dropna=False).Quantity.sum().reset_index())
        seen.add(f.name)
    replay.append(len(seen))
stream=pd.concat(aggregates).groupby(["window","Country"],dropna=False).Quantity.sum().reset_index()
stream.to_parquet(p/"monthly_quantity.parquet",index=False)
save_json({"processed_files_after_each_replay":replay,"aggregate_rows":len(stream),"note":"local replay, no Spark watermark or HDFS checkpoint"},p/"replay.json")
save_json(sorted(seen),p/"checkpoint.json")

# Part 6 rules and seeded injections.
p=OUT/"part6"
def rules(d):
    ship=pd.to_datetime(d["Ship Date"],format="%m/%d/%Y",errors="coerce")
    return {
      "missing_order_id":d["Order ID"].isna(), "missing_category":d.Category.isna(),
      "missing_sales":d.Sales.isna(), "nonpositive_sales":d.Sales.le(0),
      "invalid_quantity":d.Quantity.le(0), "fractional_quantity":d.Quantity.mod(1).ne(0),
      "duplicate_row":d.duplicated(keep="first"), "invalid_order_date":d.date.isna(),
      "invalid_ship_date":ship.isna(), "ship_before_order":ship.lt(d.date),
      "outside_expected_years":d.date.dt.year.lt(2011)|d.date.dt.year.gt(2014),
      "missing_country":d.Country.isna(), "empty_product":d["Product Name"].fillna("").str.strip().eq("")
    }
base=orders.copy()
save(pd.DataFrame([{"rule":k,"violations":int(v.sum())} for k,v in rules(base).items()]),p/"quality_counts.csv")
rng=np.random.default_rng(7); idx=rng.choice(len(base),size=30,replace=False)
dirty=base.copy(); dirty.loc[idx[:10],"Sales"]=-1; dirty.loc[idx[10:20],"Quantity"]=0; dirty.loc[idx[20:],"Category"]=None
save(pd.DataFrame([{"rule":k,"violations":int(v.sum())} for k,v in rules(dirty).items()]),p/"injected_quality_counts.csv")
save_json({"injected":30,"seed":7,"sales_negative":10,"quantity_zero":10,"category_missing":10,"note":"compare baseline and injected rule counts"},p/"injection.json")
pred["absolute_error"]=(pred.Sales-pred.pred_sales).abs()
save(pred.groupby("Category").agg(rows=("Sales","size"),mae=("absolute_error","mean")).reset_index(),p/"error_by_category.csv")
save(pred.assign(correct=pred.returned.eq(pred.pred_return)).groupby("Market").agg(rows=("correct","size"),accuracy=("correct","mean")).reset_index(),p/"accuracy_by_market.csv")
# Non-personal BI extracts, with an explicit derived expense proxy.
p=OUT/"part7"
bi=df[["Order ID","date","year","month","Country","Market","Category","Sub-Category","Quantity","Sales","Profit","returned"]].copy()
bi["expense_proxy"]=bi.Sales-bi.Profit
save(bi,p/"bi_sales.csv"); bi.head(5000).to_excel(p/"bi_sample.xlsx",index=False)
bi.head(500).to_json(p/"bi_sample.json",orient="records",date_format="iso")
save(bi.groupby(["year","Category"]).agg(sales=("Sales","sum"),profit=("Profit","sum"),units=("Quantity","sum")).reset_index(),p/"annual_category.csv")
save_json({"raw_rows":len(orders),"deduplicated_rows":len(df),"returned_order_ids":int(returns["Order ID"].nunique()),"returned_lines":int(df.returned.sum()),"sales":float(df.Sales.sum()),"profit":float(df.Profit.sum()),"years":sorted(df.year.dropna().unique().tolist())},OUT/"part8"/"results.json")
print("Completed local analytics:",OUT)
