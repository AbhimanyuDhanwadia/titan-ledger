#!/bin/bash
# Locust Load Testing Script for Titan-Ledger Optimized API
# Usage: ./run_locust_optimized.sh

locust -f tests/locustfile_optimized.py --host=http://localhost:8000
