#!/bin/sh
sleep 2

nats stream add --config /streams/jobs.json \
  --server nats://nats-container:4222 \
  --user ts-producer \
  --password ts-secret 

nats stream add --config /streams/results.json \
  --server nats://nats-container:4222 \
  --user py-worker \
  --password py-secret 