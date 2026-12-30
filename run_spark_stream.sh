#!/usr/bin/env bash
set -euo pipefail
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME="$HOME/hadoop-3.4.1"
export HADOOP_CONF_DIR="$HADOOP_HOME/etc/hadoop"
export PATH="$JAVA_HOME/bin:$HADOOP_HOME/bin:$PATH"
source "$HOME/bda/bin/activate"
cd /mnt/c/Users/lambd/Downloads/Data_analytics_huma
export PATH="$JAVA_HOME/bin:$HADOOP_HOME/bin:$PATH"
export BDA_RUN="${1:-local_run_01}"
python spark_stream.py
