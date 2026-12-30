from pathlib import Path
import os, json
from pyspark.sql import SparkSession, functions as F, types as T
root=Path(__file__).resolve().parent
run=os.environ.get("BDA_RUN","local_run_01")
base=f"hdfs://localhost:9000/user/zil-e-huma/analytics_{run}/stream"
names=["date","Country","Category","Sub-Category","Segment","Market","Region","Ship Mode","Quantity","Sales"]
schema=T.StructType([T.StructField(n,T.DoubleType() if n in ["Quantity","Sales"] else T.StringType(),True) for n in names])
spark=SparkSession.builder.master("local[2]").appName("GlobalSuperstoreUpdate").config("spark.sql.shuffle.partitions","4").getOrCreate()
spark.sparkContext.setLogLevel("WARN")
events=(spark.readStream.schema(schema).option("header",True).option("escape",'"').option("maxFilesPerTrigger",1)
        .csv(base+"/incoming").withColumn("event_time",F.to_timestamp("date")))
agg=(events.withWatermark("event_time","7 days").groupBy(F.window("event_time","30 days"),"Country")
     .agg(F.sum("Quantity").alias("units")))
def write_batch(batch,batch_id):
    batch.write.mode("overwrite").parquet(base+f"/update_batches/batch_{batch_id:04d}")
q=(agg.writeStream.outputMode("update").foreachBatch(write_batch)
   .option("checkpointLocation",base+"/update_checkpoint").trigger(availableNow=True).start())
q.awaitTermination()
progress=q.recentProgress
result={"mode":"update","batches_reported":len(progress),"last_progress":q.lastProgress,
        "note":"Each batch contains changed windows. Do not sum batch snapshots as final totals."}
(root/"Remaining_Work/part5/update_results.json").write_text(json.dumps(result,indent=2,default=str),encoding="utf-8")
print(json.dumps({"batches_reported":len(progress),"mode":"update"}),flush=True)
spark.stop()
