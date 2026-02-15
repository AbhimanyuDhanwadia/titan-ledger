"""
Database seeding script for Titan-Ledger.
Generates 1 million transaction records for load testing.
"""
import asyncio
import sys
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timedelta
from decimal import Decimal
import random

import asyncpg
from faker import Faker
from tqdm import tqdm

# Add parent directory to path to import config
sys.path.insert(0, str(Path(__file__).parent.parent))
from app.core.config import settings

# Initialize Faker
fake = Faker()

# Configuration
TOTAL_RECORDS = 1_000_000
BATCH_SIZE = 10_000
TICKERS = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'AMD', 'NFLX', 'DIS']
TRANSACTION_TYPES = ['BUY', 'SELL']
STATUSES = ['PENDING', 'COMPLETED']


async def create_table(conn: asyncpg.Connection):
    """Drop and recreate the transactions table."""
    print("🗑️  Dropping existing 'transactions' table if exists...")
    await conn.execute("DROP TABLE IF EXISTS transactions;")
    
    print("🏗️  Creating 'transactions' table...")
    await conn.execute("""
        CREATE TABLE transactions (
            id UUID PRIMARY KEY,
            user_id INTEGER NOT NULL,
            ticker VARCHAR(10) NOT NULL,
            amount DECIMAL(15, 2) NOT NULL,
            type VARCHAR(10) NOT NULL,
            status VARCHAR(20) NOT NULL,
            created_at TIMESTAMP NOT NULL
        );
    """)
    print("✅ Table created successfully (NO indexes added)")


def generate_batch(batch_size: int) -> list:
    """Generate a batch of fake transaction records."""
    records = []
    base_date = datetime.now() - timedelta(days=365)
    
    for _ in range(batch_size):
        record = (
            uuid4(),  # id
            random.randint(1, 100_000),  # user_id
            random.choice(TICKERS),  # ticker
            Decimal(str(round(random.uniform(10.0, 10000.0), 2))),  # amount
            random.choice(TRANSACTION_TYPES),  # type
            random.choice(STATUSES),  # status
            fake.date_time_between(start_date=base_date, end_date='now')  # created_at
        )
        records.append(record)
    
    return records


async def seed_database():
    """Main seeding function."""
    print(f"🚀 Starting database seeding process...")
    print(f"📊 Target: {TOTAL_RECORDS:,} records")
    print(f"📦 Batch size: {BATCH_SIZE:,}")
    print(f"🔗 Database: {settings.DATABASE_URL}")
    print()
    
    # Connect to database
    conn = await asyncpg.connect(settings.DATABASE_URL)
    
    try:
        # Create table
        await create_table(conn)
        
        # Calculate number of batches
        num_batches = TOTAL_RECORDS // BATCH_SIZE
        
        print(f"\n💾 Inserting {TOTAL_RECORDS:,} records in {num_batches} batches...")
        
        # Progress bar
        with tqdm(total=TOTAL_RECORDS, desc="Seeding", unit="records") as pbar:
            for batch_num in range(num_batches):
                # Generate batch data
                records = generate_batch(BATCH_SIZE)
                
                # Use copy_records_to_table for maximum performance
                await conn.copy_records_to_table(
                    'transactions',
                    records=records,
                    columns=['id', 'user_id', 'ticker', 'amount', 'type', 'status', 'created_at']
                )
                
                pbar.update(BATCH_SIZE)
        
        # Verify count
        count = await conn.fetchval("SELECT COUNT(*) FROM transactions;")
        print(f"\n✅ Seeding complete!")
        print(f"📈 Total records in database: {count:,}")
        
    finally:
        await conn.close()
        print("🔌 Database connection closed")


if __name__ == "__main__":
    print("=" * 60)
    print("🏦 TITAN-LEDGER DATABASE SEEDER")
    print("=" * 60)
    asyncio.run(seed_database())
