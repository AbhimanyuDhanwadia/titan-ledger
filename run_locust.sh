#!/bin/bash
# Locust Load Testing Script for Titan-Ledger Naive API
# Usage: ./run_locust.sh

locust -f tests/locustfile.py --host=http://localhost:8000
