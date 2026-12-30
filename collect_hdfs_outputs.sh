#!/usr/bin/env bash
set -euo pipefail
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME="$HOME/hadoop-3.4.1"
export HADOOP_CONF_DIR="$HADOOP_HOME/etc/hadoop"
export PATH="$JAVA_HOME/bin:$HADOOP_HOME/bin:$PATH"
cd /mnt/c/Users/lambd/Downloads/Data_analytics_huma
hdfs dfs -ls -R /user/zil-e-huma/analytics_local_run_01 > Remaining_Work/part2/hdfs_listing.txt
stage=$(mktemp -d)
hdfs dfs -get /user/zil-e-huma/analytics_local_run_01/models "$stage/models"
hdfs dfs -get /user/zil-e-huma/analytics_local_run_01/stream/output "$stage/output"
test -z "$(find Remaining_Work/part4/spark_models -mindepth 1 -print -quit 2>/dev/null || true)"
test ! -e Remaining_Work/part5/spark_window_output
mkdir -p Remaining_Work/part4/spark_models
cp -r "$stage/models/." Remaining_Work/part4/spark_models/
cp -r "$stage/output" Remaining_Work/part5/spark_window_output
