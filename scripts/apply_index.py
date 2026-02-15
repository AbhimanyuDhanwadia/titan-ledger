"""
Apply Database Index - Performance Optimization Script
Creates a B-tree index on the user_id column to dramatically improve query performance.
"""
import asyncio
import sys
from pathlib import Path

import asyncpg

# Add parent directory to path to import config
sys.path.insert(0, str(Path(__file__).parent.parent))
from app.core.config import settings


async def apply_index():
    """
    Apply B-tree index on user_id column.
    
    Benefits:
    - Converts O(n) full table scan to O(log n) index lookup
    - Dramatically reduces query time for user_id lookups
    - Uses CONCURRENTLY to avoid locking the table during creation
    
    Index type: B-tree (default, optimal for equality and range queries)
    """
    print("=" * 60)
    print("🔧 APPLYING DATABASE INDEX")
    print("=" * 60)
    print(f"📊 Database: {settings.DATABASE_URL}")
    print(f"📋 Index: idx_transactions_user_id")
    print(f"🔍 Column: user_id")
    print(f"🌲 Type: B-tree")
    print()
    
    # Connect to database
    conn = await asyncpg.connect(settings.DATABASE_URL)
    
    try:
        print("🏗️  Creating index CONCURRENTLY (non-blocking)...")
        
        # CREATE INDEX CONCURRENTLY allows reads/writes during index creation
        # IF NOT EXISTS prevents errors if index already exists
        await conn.execute("""
            CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_transactions_user_id 
            ON transactions (user_id);
        """)
        
        print("✅ B-Tree Index Applied Successfully")
        
        # Verify index was created
        index_info = await conn.fetchrow("""
            SELECT 
                schemaname,
                tablename,
                indexname,
                indexdef
            FROM pg_indexes
            WHERE indexname = 'idx_transactions_user_id';
        """)
        
        if index_info:
            print(f"\n📈 Index Details:")
            print(f"   Table: {index_info['tablename']}")
            print(f"   Index: {index_info['indexname']}")
            print(f"   Definition: {index_info['indexdef']}")
        
        # Show index size
        index_size = await conn.fetchval("""
            SELECT pg_size_pretty(pg_relation_size('idx_transactions_user_id'));
        """)
        print(f"   Size: {index_size}")
        
    except asyncpg.PostgresError as e:
        print(f"❌ Error applying index: {e}")
        sys.exit(1)
    finally:
        await conn.close()
        print("\n🔌 Database connection closed")


if __name__ == "__main__":
    asyncio.run(apply_index())
