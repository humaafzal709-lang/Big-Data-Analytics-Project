"""Structured Streaming on new HDFS paths. Requires run_spark_remaining.sh first."""
from pathlib import Path
import csv, json, subprocess, os
from pyspark.sql import SparkSession, functions as F, types as T
from pyspark.ml import PipelineModel
root=Path(__file__).resolve().parent
out=root/"Remaining_Work"/"part5"
run=os.environ.get("BDA_RUN","local_run_01")
base=f"hdfs://localhost:9000/user/zil-e-huma/analytics_{run}"
model_base=os.environ.get("BDA_MODEL_BASE","hdfs://localhost:9000/user/zil-e-huma/analytics_local_run_01")
def hdfs(*args):
    exe=str(Path.home()/"hadoop-3.4.1/bin/hdfs")
    run_result=subprocess.run([exe,"dfs",*args],check=False,capture_output=True,text=True)
    if run_result.returncode:
        raise RuntimeError(run_result.stderr)
    return run_result.stdout
incoming=base+"/stream/incoming"
hdfs("-mkdir","-p",incoming)
# Prepare narrow, non-personal CSV batches from the already sorted local replay.
staging=out/"spark_batches"; staging.mkdir(exist_ok=True)
names=["date","Country","Category","Sub-Category","Segment","Market","Region","Ship Mode","Quantity","Sales"]
for path in sorted((out/"incoming").glob("*.csv")):
    with path.open(encoding="utf-8",newline="") as src, (staging/path.name).open("w",encoding="utf-8",newline="") as dst:
        reader=csv.DictReader(src); writer=csv.DictWriter(dst,fieldnames=names,extrasaction="ignore")
        writer.writeheader(); writer.writerows(reader)
files=sorted(staging.glob("*.csv"))
for file in files[:-1]: hdfs("-put",str(file),incoming+"/")
schema=T.StructType([T.StructField(n,T.DoubleType() if n in ["Quantity","Sales"] else T.StringType(),True) for n in names])
spark=(SparkSession.builder.master("local[2]").appName("GlobalSuperstoreStreaming")
       .config("spark.sql.shuffle.partitions","4").config("spark.sql.session.timeZone","UTC").getOrCreate())
spark.sparkContext.setLogLevel("WARN")
def source():
    return (spark.readStream.schema(schema).option("header",True).option("escape",'"')
        .option("maxFilesPerTrigger",1).csv(incoming)
        .withColumn("event_time",F.to_timestamp("date")))
events=source()
windowed=(events.withWatermark("event_time","7 days")
          .groupBy(F.window("event_time","30 days"),"Country").agg(F.sum("Quantity").alias("units")))
def run_append():
    query=(windowed.writeStream.format("parquet").outputMode("append")
           .option("path",base+"/stream/output").option("checkpointLocation",base+"/stream/checkpoint")
           .trigger(availableNow=True).start())
    query.awaitTermination()
    return {"id":str(query.id),"progress":query.lastProgress}
first=run_append()
before=spark.read.parquet(base+"/stream/output").count()
hdfs("-put",str(files[-1]),incoming+"/")
second=run_append()
after=spark.read.parquet(base+"/stream/output").count()
third=run_append()
after_restart=spark.read.parquet(base+"/stream/output").count()
model=PipelineModel.load(model_base+"/models/linear")
enriched=(source().withColumn("year",F.year("event_time")).withColumn("month_num",F.month("event_time")))
pred=model.transform(enriched).select("date","Country","Category","prediction")
query=(pred.writeStream.format("parquet").outputMode("append")
       .option("path",base+"/stream/predictions").option("checkpointLocation",base+"/stream/pred_checkpoint")
       .trigger(availableNow=True).start())
query.awaitTermination()
result={"rows_before_last_file":before,"rows_after_last_file":after,"rows_after_restart":after_restart,
        "prediction_rows":spark.read.parquet(base+"/stream/predictions").count(),
        "note":"30-day windows, 7-day watermark. Final windows wait for later event time.",
        "first_progress":first["progress"],"second_progress":second["progress"],"restart_progress":third["progress"]}
(out/"spark_stream_results.json").write_text(json.dumps(result,indent=2,default=str),encoding="utf-8")
print(json.dumps({k:v for k,v in result.items() if not k.endswith("progress")},indent=2),flush=True)
spark.stop()
