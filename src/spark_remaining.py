"""Run in the existing Ubuntu Spark environment. Writes only a new project output directory."""
from pathlib import Path
import json, os, time
from pyspark.sql import SparkSession, functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler, StandardScaler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.evaluation import RegressionEvaluator, MulticlassClassificationEvaluator
from pyspark.ml.tuning import CrossValidator, ParamGridBuilder

root=Path(__file__).resolve().parent
out=root/"Remaining_Work"
run=os.environ.get("BDA_RUN","local_run_01")
base=f"hdfs://localhost:9000/user/zil-e-huma/analytics_{run}"
spark=(SparkSession.builder.master("local[2]").appName("GlobalSuperstoreRemaining")
       .config("spark.sql.shuffle.partitions","4").config("spark.sql.session.timeZone","UTC").getOrCreate())
spark.sparkContext.setLogLevel("WARN")
def write(obj,name):
    (out/name).write_text(json.dumps(obj,indent=2,default=str),encoding="utf-8")
def csv(path):
    return spark.read.option("header",True).option("escape",'"').csv(path)
raw=csv("hdfs://localhost:9000/user/zil-e-huma/global_superstore.csv")
returns=csv((root/"tmp/Returns.csv").as_uri())
df=(raw.dropDuplicates()
    .withColumn("Sales",F.col("Sales").cast("double"))
    .withColumn("Profit",F.col("Profit").cast("double"))
    .withColumn("Quantity",F.col("Quantity").cast("double"))
    .withColumn("order_date",F.to_date("Order Date","M/d/yyyy"))
    .withColumn("year",F.year("order_date")).withColumn("month_num",F.month("order_date")))
returned=returns.select("Order ID").distinct().withColumn("returned",F.lit(1.0))
df=df.join(returned,"Order ID","left").fillna({"returned":0.0}).cache()
print("Spark version",spark.version,"rows",df.count(),flush=True)
q=(df.groupBy("year","Category").agg(F.sum("Sales").alias("sales")))
q.write.mode("errorifexists").parquet(base+"/category_year")
df.select("year","Category","Sales","Quantity").write.mode("errorifexists").option("header",True).csv(base+"/sales_csv")
df.select("year","Category","Sales","Quantity").write.mode("errorifexists").parquet(base+"/sales_parquet")
def size(path):
    sc=spark.sparkContext
    fs=sc._jvm.org.apache.hadoop.fs.FileSystem.get(sc._jsc.hadoopConfiguration())
    return fs.getContentSummary(sc._jvm.org.apache.hadoop.fs.Path(path)).getLength()
write({"rows":df.count(),"csv_bytes":size(base+"/sales_csv"),"parquet_bytes":size(base+"/sales_parquet"),"hdfs_base":base},"part2/spark_hdfs.json")

cats=["Category","Sub-Category","Segment","Market","Region","Ship Mode"]
nums=["Quantity","year","month_num"]
df=df.dropna(subset=cats+nums+["Sales","Order ID"])
train=df.filter(F.pmod(F.xxhash64("Order ID"),F.lit(5))!=0).cache()
test=df.filter(F.pmod(F.xxhash64("Order ID"),F.lit(5))==0).cache()
indices=[StringIndexer(inputCol=c,outputCol=f"idx{i}",handleInvalid="keep") for i,c in enumerate(cats)]
encoder=OneHotEncoder(inputCols=[f"idx{i}" for i in range(len(cats))],
                      outputCols=[f"enc{i}" for i in range(len(cats))],handleInvalid="keep")
assembler=VectorAssembler(inputCols=[f"enc{i}" for i in range(len(cats))]+nums,outputCol="unscaled")
scaler=StandardScaler(inputCol="unscaled",outputCol="features",withMean=False,withStd=True)
stages=indices+[encoder,assembler,scaler]
linear=LinearRegression(featuresCol="features",labelCol="Sales",maxIter=30,regParam=0.01)
reg=Pipeline(stages=stages+[linear]).fit(train)
def regression(m):
    pred=m.transform(test)
    return {metric:RegressionEvaluator(labelCol="Sales",predictionCol="prediction",metricName=metric).evaluate(pred) for metric in ["rmse","mae","r2"]}
grid=ParamGridBuilder().addGrid(linear.regParam,[0.01,1.0]).addGrid(linear.elasticNetParam,[0.5]).build()
cv=CrossValidator(estimator=Pipeline(stages=stages+[linear]),estimatorParamMaps=grid,
                  evaluator=RegressionEvaluator(labelCol="Sales",metricName="rmse"),numFolds=5,seed=7,parallelism=1,foldCol="fold")
tuned=cv.fit(train.withColumn("fold",F.pmod(F.xxhash64("Order ID",F.lit(7)),F.lit(5)).cast("int")))
log=Pipeline(stages=stages+[LogisticRegression(featuresCol="features",labelCol="returned",maxIter=30)]).fit(train)
forest=Pipeline(stages=stages+[RandomForestClassifier(featuresCol="features",labelCol="returned",numTrees=100,maxDepth=5,seed=7)]).fit(train)
def classification(m,part):
    pred=m.transform(part)
    tp=pred.filter((F.col("returned")==1)&(F.col("prediction")==1)).count()
    fp=pred.filter((F.col("returned")==0)&(F.col("prediction")==1)).count()
    fn=pred.filter((F.col("returned")==1)&(F.col("prediction")==0)).count()
    return {"accuracy":MulticlassClassificationEvaluator(labelCol="returned",metricName="accuracy").evaluate(pred),
            "positive_f1":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0}
metrics={"train_rows":train.count(),"test_rows":test.count(),"linear":regression(reg),
         "elastic_net":regression(tuned.bestModel),"cv_rmse":list(tuned.avgMetrics),
         "logistic":{k:classification(log,v) for k,v in [("train",train),("test",test)]},
         "forest":{k:classification(forest,v) for k,v in [("train",train),("test",test)]},
         "split":"Order ID hash, 80/20; five CV folds grouped by Order ID"}
write(metrics,"part4/spark_metrics.json")
from pyspark.ml import PipelineModel
for name,model in [("linear",reg),("elastic_net",tuned.bestModel),("logistic",log),("forest",forest)]:
    path=base+"/models/"+name
    model.write().save(path)
    loaded=PipelineModel.load(path)
    sample=loaded.transform(test.limit(1)).select("prediction").first()
    write({"prediction":sample[0],"path":path},f"part4/spark_{name}_example.json")
testpred=reg.transform(test)
errors=(testpred.withColumn("abs_error",F.abs(F.col("Sales")-F.col("prediction")))
        .groupBy("Category").agg(F.count("*").alias("rows"),F.avg("abs_error").alias("mae")))
write([r.asDict() for r in errors.collect()],"part6/spark_error_by_category.json")
print(json.dumps(metrics,indent=2),flush=True)
spark.stop()
