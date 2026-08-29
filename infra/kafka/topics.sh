#!/bin/bash
BROKER="localhost:9092"
echo "Creating Kafka topics..."
kafka-topics --bootstrap-server $BROKER --create --if-not-exists --topic url.clicks --partitions 6 --replication-factor 1
kafka-topics --bootstrap-server $BROKER --create --if-not-exists --topic url.created --partitions 3 --replication-factor 1
kafka-topics --bootstrap-server $BROKER --create --if-not-exists --topic url.expired --partitions 3 --replication-factor 1
echo "Done!" && kafka-topics --bootstrap-server $BROKER --list
