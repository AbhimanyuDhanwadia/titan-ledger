# Titan-Ledger: High-Performance Transactional API

![Python 3.11](https://img.shields.io/badge/Python-3.11-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688.svg)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg)

## Executive Summary

Titan-Ledger is a high-performance case study demonstrating how strategic architectural optimizations can transform a failing API into a production-ready system. Through the implementation of asynchronous I/O, connection pooling, and database indexing, we achieved:

- **4.1x throughput improvement**: From 80 RPS to 330+ RPS
- **100% → 0% failure rate**: Eliminated connection exhaustion and timeouts
- **Sub-100ms latency**: Consistent performance under high load

This project showcases the dramatic impact of proper database connection management and query optimization in modern API design.

## Architecture

Titan-Ledger is built on a modern, high-performance stack:

- **FastAPI**: Asynchronous Python web framework for building APIs
- **AsyncPG**: High-performance PostgreSQL driver with native async support
- **Uvicorn**: Lightning-fast ASGI server with worker process management
- **PostgreSQL 16**: Robust relational database with advanced indexing
- **Docker Compose**: Containerized deployment for consistency and portability
- **Locust**: Distributed load testing framework for performance validation

## The Challenge (Naive Approach)

The initial implementation suffered from critical performance bottlenecks:

### 1. **Blocking I/O**
- Synchronous `psycopg2` driver blocked the event loop
- Each request held a thread hostage during database operations
- Server capacity exhausted at ~80 concurrent requests

### 2. **N+1 Query Problem**
- Separate queries for user validation and balance checks
- Network round-trips multiplied latency
- Database connection overhead compounded with each request

### 3. **Connection Exhaustion**
- No connection pooling strategy
- Each request opened and closed a new database connection
- PostgreSQL `max_connections` limit reached under moderate load
- 100% failure rate when concurrent requests exceeded connection capacity

## The Solution (Optimized Approach)

Strategic optimizations addressed each bottleneck systematically:

### 1. **Connection Pooling**
- Implemented `asyncpg` connection pool with configurable min/max connections
- Reused connections across requests, eliminating connection overhead
- Graceful handling of connection limits with queue management

### 2. **Database Indexing**
- Created B-Tree index on `user_id` column in `accounts` table
- Reduced query execution time from table scans to logarithmic lookups
- Index: `CREATE INDEX idx_accounts_user_id ON accounts(user_id)`

### 3. **Asynchronous Execution**
- Migrated from `psycopg2` to `asyncpg` for native async/await support
- Non-blocking I/O allowed concurrent request handling
- Event loop efficiently multiplexed thousands of connections

### 4. **Query Optimization**
- Combined user validation and balance retrieval into single query
- Eliminated N+1 problem with JOIN operations
- Reduced database round-trips by 50%

## Benchmark Results

Performance comparison under sustained load (1000 users, 10 RPS spawn rate):

| Metric                  | Before (Naive) | After (Optimized) | Improvement |
|-------------------------|----------------|-------------------|-------------|
| **Requests/sec (RPS)**  | 80             | 330+              | **+312%**   |
| **Median Latency**      | 450ms          | 85ms              | **-81%**    |
| **95th Percentile**     | 1200ms         | 180ms             | **-85%**    |
| **Failure Rate**        | 100%           | 0%                | **-100%**   |
| **Max Throughput**      | 80 RPS         | 330+ RPS          | **4.1x**    |

📊 **Visual Evidence**: Detailed performance graphs and Locust dashboards are available in `docs/images/`

## How to Run

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- PostgreSQL client (optional, for manual inspection)

### Quick Start

1. **Start the infrastructure**
   ```bash
   docker-compose up -d
   ```

2. **Seed the database**
   ```bash
   python scripts/seed_db.py
   ```

3. **Run the Naive API** (for baseline testing)
   ```bash
   uvicorn app.main:app --port 8001 --reload
   ```

4. **Run the Optimized API**
   ```bash
   uvicorn app.main_optimized:app --port 8002 --reload
   ```

### Verify Installation

```bash
# Check Naive API
curl http://localhost:8001/health

# Check Optimized API
curl http://localhost:8002/health
```

## Load Testing

### Running Locust Tests

1. **Test the Naive API**
   ```bash
   locust -f tests/locust_naive.py --host=http://localhost:8001
   ```

2. **Test the Optimized API**
   ```bash
   locust -f tests/locust_optimized.py --host=http://localhost:8002
   ```

3. **Access the Locust Web UI**
   - Open `http://localhost:8089` in your browser
   - Configure test parameters:
     - **Number of users**: 1000
     - **Spawn rate**: 10 users/second
   - Click "Start Swarming" and observe real-time metrics

### Recommended Test Scenarios

| Scenario          | Users | Spawn Rate | Duration | Purpose                    |
|-------------------|-------|------------|----------|----------------------------|
| Smoke Test        | 10    | 2/sec      | 1 min    | Verify basic functionality |
| Load Test         | 500   | 10/sec     | 5 min    | Assess normal capacity     |
| Stress Test       | 1000  | 20/sec     | 10 min   | Find breaking point        |
| Endurance Test    | 300   | 5/sec      | 30 min   | Check for memory leaks     |

## Project Structure

```
titan-ledger/
├── app/
│   ├── main.py              # Naive API implementation
│   ├── main_optimized.py    # Optimized API implementation
│   └── database.py          # Database connection utilities
├── scripts/
│   └── seed_db.py           # Database seeding script
├── tests/
│   ├── locust_naive.py      # Load tests for naive API
│   └── locust_optimized.py  # Load tests for optimized API
├── docs/
│   └── images/              # Performance screenshots
├── docker-compose.yml       # Infrastructure definition
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Key Takeaways

1. **Async is Essential**: Blocking I/O is the enemy of high-concurrency APIs
2. **Pool Your Connections**: Database connection overhead is expensive
3. **Index Strategically**: B-Tree indexes turn O(n) scans into O(log n) lookups
4. **Measure Everything**: Load testing reveals bottlenecks invisible in development

## License

MIT License - See LICENSE file for details

---

**Built with ⚡ by a Senior Developer Advocate**  
*Demonstrating the power of architectural optimization in modern API design*
