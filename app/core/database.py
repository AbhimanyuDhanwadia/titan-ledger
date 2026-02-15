"""
Database connection pool management for Titan-Ledger.
Uses asyncpg for high-performance async PostgreSQL operations.
"""
import asyncpg
import logging
from app.core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global connection pool - will be initialized during app startup
pool: asyncpg.Pool = None


async def get_pool():
    """
    Get the current database connection pool.
    
    Returns:
        asyncpg.Pool: The active connection pool, or None if not initialized
    """
    global pool
    return pool


async def create_pool():
    """
    Create and initialize the asyncpg connection pool.
    
    Connection pooling benefits:
    - Reuses connections instead of creating new ones per request
    - Multiplexes many requests onto a fixed number of connections
    - Reduces connection overhead and database load
    
    Pool configuration:
    - min_size=10: Minimum connections kept alive
    - max_size=20: Maximum concurrent connections
    
    Raises:
        Exception: Re-raises any connection errors to fail fast
    """
    global pool
    
    logger.info("=" * 60)
    logger.info("🔌 INITIALIZING DATABASE CONNECTION POOL")
    logger.info("=" * 60)
    logger.info(f"📊 Database URL: {settings.DATABASE_URL}")
    logger.info(f"📈 Pool Config: min_size=10, max_size=20, timeout=60s")
    
    try:
        logger.info("🔄 Attempting to create connection pool...")
        
        pool = await asyncpg.create_pool(
            dsn=settings.DATABASE_URL,
            min_size=10,
            max_size=20,
            command_timeout=60
        )
        
        logger.info("✅ Database pool created successfully!")
        logger.info(f"✅ Pool status: min_size=10, max_size=20")
        logger.info(f"✅ Pool object ID: {id(pool)}")
        print(f"✅ Database pool created: min_size=10, max_size=20")
        
    except asyncpg.InvalidCatalogNameError as e:
        logger.error("❌ DATABASE DOES NOT EXIST")
        logger.error(f"❌ Error: {e}")
        logger.error("💡 Solution: Create the database first")
        raise
        
    except asyncpg.InvalidPasswordError as e:
        logger.error("❌ AUTHENTICATION FAILED")
        logger.error(f"❌ Error: {e}")
        logger.error("💡 Solution: Check username/password in DATABASE_URL")
        raise
        
    except asyncpg.CannotConnectNowError as e:
        logger.error("❌ DATABASE IS STARTING UP")
        logger.error(f"❌ Error: {e}")
        logger.error("💡 Solution: Wait for database to finish starting")
        raise
        
    except ConnectionRefusedError as e:
        logger.error("❌ CONNECTION REFUSED")
        logger.error(f"❌ Error: {e}")
        logger.error("💡 Solution: Check if PostgreSQL is running and accessible")
        logger.error(f"💡 Database URL: {settings.DATABASE_URL}")
        raise
        
    except OSError as e:
        logger.error("❌ NETWORK/OS ERROR")
        logger.error(f"❌ Error: {e}")
        logger.error("💡 Solution: Check network connectivity and firewall settings")
        raise
        
    except Exception as e:
        logger.error("❌ UNEXPECTED ERROR DURING POOL CREATION")
        logger.error(f"❌ Error Type: {type(e).__name__}")
        logger.error(f"❌ Error Message: {e}")
        logger.error(f"❌ Database URL: {settings.DATABASE_URL}")
        logger.error("💡 Solution: Check logs above for details")
        raise


async def close_pool():
    """
    Close the connection pool gracefully.
    Called during application shutdown.
    """
    global pool
    
    if pool is not None:
        logger.info("🔌 Closing database connection pool...")
        await pool.close()
        pool = None  # Reset to None after closing
        logger.info("✅ Database pool closed successfully")
        print("🔌 Database pool closed")
    else:
        logger.warning("⚠️  Pool was already None, nothing to close")
