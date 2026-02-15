#!/usr/bin/env python3
"""
Database Connection Debug Script
Tests database connectivity using the exact same asyncpg logic as the main application.
"""
import asyncio
import asyncpg
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.config import settings


async def test_connection():
    """
    Test database connection using the same configuration as the main app.
    """
    print("\n" + "=" * 60)
    print("🔍 DATABASE CONNECTION DEBUG SCRIPT")
    print("=" * 60)
    print(f"📊 Database URL: {settings.DATABASE_URL}")
    print("=" * 60 + "\n")
    
    try:
        print("🔄 Step 1: Attempting to create connection pool...")
        
        pool = await asyncpg.create_pool(
            dsn=settings.DATABASE_URL,
            min_size=10,
            max_size=20,
            command_timeout=60
        )
        
        print("✅ Step 1: Connection pool created successfully!\n")
        
        print("🔄 Step 2: Testing connection with a simple query...")
        
        async with pool.acquire() as conn:
            result = await conn.fetchval("SELECT 1")
            print(f"✅ Step 2: Query executed successfully! Result: {result}\n")
        
        print("🔄 Step 3: Checking database version...")
        
        async with pool.acquire() as conn:
            version = await conn.fetchval("SELECT version()")
            print(f"✅ Step 3: PostgreSQL Version:")
            print(f"   {version}\n")
        
        print("🔄 Step 4: Checking if 'transactions' table exists...")
        
        async with pool.acquire() as conn:
            table_exists = await conn.fetchval(
                """
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'transactions'
                )
                """
            )
            
            if table_exists:
                print("✅ Step 4: 'transactions' table exists\n")
                
                # Count rows
                row_count = await conn.fetchval("SELECT COUNT(*) FROM transactions")
                print(f"📊 Table Statistics:")
                print(f"   Total transactions: {row_count:,}\n")
            else:
                print("⚠️  Step 4: 'transactions' table does NOT exist")
                print("💡 You may need to run database migrations/seeding\n")
        
        print("🔄 Step 5: Closing connection pool...")
        await pool.close()
        print("✅ Step 5: Connection pool closed successfully\n")
        
        print("=" * 60)
        print("✅ CONNECTION SUCCESSFUL")
        print("=" * 60)
        print("✅ All database connectivity tests passed!")
        print("✅ Your application should be able to connect to the database.")
        print("=" * 60 + "\n")
        
        return True
        
    except asyncpg.InvalidCatalogNameError as e:
        print("=" * 60)
        print("❌ CONNECTION FAILED: DATABASE DOES NOT EXIST")
        print("=" * 60)
        print(f"Error: {e}")
        print("\n💡 Solution:")
        print("   1. Create the database:")
        print("      docker exec -it titan-ledger-db psql -U titan -c 'CREATE DATABASE titan_ledger;'")
        print("   2. Or check your DATABASE_URL configuration")
        print("=" * 60 + "\n")
        return False
        
    except asyncpg.InvalidPasswordError as e:
        print("=" * 60)
        print("❌ CONNECTION FAILED: AUTHENTICATION ERROR")
        print("=" * 60)
        print(f"Error: {e}")
        print("\n💡 Solution:")
        print("   Check your username and password in DATABASE_URL")
        print(f"   Current URL: {settings.DATABASE_URL}")
        print("=" * 60 + "\n")
        return False
        
    except ConnectionRefusedError as e:
        print("=" * 60)
        print("❌ CONNECTION FAILED: CONNECTION REFUSED")
        print("=" * 60)
        print(f"Error: {e}")
        print("\n💡 Solution:")
        print("   1. Check if PostgreSQL is running:")
        print("      docker ps | grep titan-ledger-db")
        print("   2. Check if the port is correct (default: 5432)")
        print("   3. Check if Docker containers are up:")
        print("      docker-compose ps")
        print(f"   4. Current DATABASE_URL: {settings.DATABASE_URL}")
        print("=" * 60 + "\n")
        return False
        
    except OSError as e:
        print("=" * 60)
        print("❌ CONNECTION FAILED: NETWORK/OS ERROR")
        print("=" * 60)
        print(f"Error: {e}")
        print("\n💡 Solution:")
        print("   1. Check network connectivity")
        print("   2. Check firewall settings")
        print("   3. Verify Docker networking:")
        print("      docker network ls")
        print("      docker network inspect titan-ledger_titan-network")
        print("=" * 60 + "\n")
        return False
        
    except Exception as e:
        print("=" * 60)
        print("❌ CONNECTION FAILED: UNEXPECTED ERROR")
        print("=" * 60)
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {e}")
        print(f"\nDatabase URL: {settings.DATABASE_URL}")
        print("=" * 60 + "\n")
        return False


if __name__ == "__main__":
    success = asyncio.run(test_connection())
    sys.exit(0 if success else 1)
