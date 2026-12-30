from pathlib import Path
import json, time
from pyspark.sql import SparkSession, functions as F, types as T, Window
root=Path(__file__).resolve().parent
out=root/"Remaining_Work"
spark=(SparkSession.builder.master("local[2]").appName("GlobalSuperstoreChecks")
       .config("spark.sql.shuffle.partitions","4").getOrCreate())
spark.sparkContext.setLogLevel("WARN")
df=(spark.read.option("header",True).option("escape",'"')
    .csv("hdfs://localhost:9000/user/zil-e-huma/global_superstore.csv")
    .withColumn("Sales",F.col("Sales").cast("double"))
    .withColumn("Quantity",F.col("Quantity").cast("double"))
    .withColumn("order_date",F.to_date("Order Date","M/d/yyyy"))
    .withColumn("ship_date",F.to_date("Ship Date","M/d/yyyy")).cache())
def initial(s): return s.strip()[:1].upper() if s else ""
def tag(s): return "priority" if s is not None and s>=500 else "standard"
def band(s): return "missing" if s is None else "low" if s<100 else "medium" if s<500 else "high"
def norm(s): return " ".join(s.lower().split()) if s else ""
ui=F.udf(initial,T.StringType()); ut=F.udf(tag,T.StringType())
ub=F.udf(band,T.StringType()); un=F.udf(norm,T.StringType())
udfs=(df.withColumn("initial",ui("Category")).withColumn("tag",ut("Sales"))
      .withColumn("band",ub("Sales")).withColumn("normalized",un("Category")))
rows=[r.asDict() for r in udfs.select("Category","Sales","initial","tag","band","normalized").limit(10).collect()]
def measure(frame):
    start=time.perf_counter()
    values=frame.select("normalized").collect()
    return time.perf_counter()-start, [r[0] for r in values]
u=udfs.select(un("Category").alias("normalized"))
b=df.select(F.lower(F.regexp_replace(F.trim(F.coalesce("Category",F.lit(""))),r"\s+"," ")).alias("normalized"))
utime,uv=measure(u); btime,bv=measure(b)
assert sorted(uv)==sorted(bv)
df.createOrReplaceTempView("orders")
pivot=spark.sql("SELECT year(order_date) AS year, SUM(CASE WHEN Category='Furniture' THEN Sales ELSE 0 END) AS furniture, SUM(CASE WHEN Category='Technology' THEN Sales ELSE 0 END) AS technology, SUM(CASE WHEN Category='Office Supplies' THEN Sales ELSE 0 END) AS office_supplies FROM orders GROUP BY year(order_date) ORDER BY year")
try:
    # The manual's math example depends on orders_udf having been defined earlier.
    eval("orders_udf",{})
except NameError as e:
    error=f"{type(e).__name__}: {e}"
orders_udf=df.withColumn("Price Category",ub("Sales"))
fixed=(orders_udf.withColumn("DiscountedPrice",F.round(F.col("Sales")*0.9,2))
       .withColumn("BonusPoints",F.ceil(F.col("Sales")/100)))
result={"udf_sample":rows,"udf_seconds":utime,"builtin_seconds":btime,
        "timing_note":"single collect per method; includes Python transfer and warm-up",
        "same_values":True,"udf_plan":u._jdf.queryExecution().toString(),
        "builtin_plan":b._jdf.queryExecution().toString(),
        "sql_pivot":[r.asDict() for r in pivot.collect()],
        "standalone_missing_prerequisite_error":error,
        "fixed_sample":[r.asDict() for r in fixed.select("Sales","Price Category","DiscountedPrice","BonusPoints").limit(5).collect()]}
(out/"part2/spark_udf_checks.json").write_text(json.dumps(result,indent=2,default=str),encoding="utf-8")
rules={
 "missing_order_id":F.col("Order ID").isNull(),"missing_category":F.col("Category").isNull(),
 "missing_sales":F.col("Sales").isNull(),"nonpositive_sales":F.col("Sales")<=0,
 "invalid_quantity":F.col("Quantity")<=0,"fractional_quantity":F.col("Quantity")%1!=0,
 "invalid_order_date":F.col("order_date").isNull(),"invalid_ship_date":F.col("ship_date").isNull(),
 "ship_before_order":F.col("ship_date")<F.col("order_date"),
 "outside_expected_years":~F.year("order_date").between(2011,2014),
 "missing_country":F.col("Country").isNull(),
 "empty_product":F.length(F.trim(F.coalesce("Product Name",F.lit(""))))==0}
def counts(frame):
    row=frame.agg(*[F.sum(F.when(expr,1).otherwise(0)).alias(name) for name,expr in rules.items()]).first()
    return row.asDict()
baseline=counts(df)
numbered=df.withColumn("_n",F.row_number().over(Window.orderBy(F.rand(7)))).cache()
dirty=(numbered.withColumn("Sales",F.when(F.col("_n")<=10,F.lit(-1.0)).otherwise(F.col("Sales")))
       .withColumn("Quantity",F.when(F.col("_n").between(11,20),F.lit(0.0)).otherwise(F.col("Quantity")))
       .withColumn("Category",F.when(F.col("_n").between(21,30),F.lit(None).cast("string")).otherwise(F.col("Category"))))
quality={"baseline":baseline,"injected":counts(dirty),"seed":7,"injected_rows":30,
         "duplicate_rows":df.count()-df.dropDuplicates().count()}
(out/"part6/spark_quality.json").write_text(json.dumps(quality,indent=2),encoding="utf-8")
print(json.dumps(quality,indent=2),flush=True)
spark.stop()
