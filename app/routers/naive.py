"""
Naive (Unoptimized) Router - Performance Baseline
This router intentionally uses anti-patterns for benchmarking:
- Creates a new database connection for every request
- No connection pooling
- Queries unindexed columns
- Uses SELECT * instead of specific columns
"""
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException
import psycopg2
import psycopg2.extras

from app.core.config import settings

router = APIRouter(tags=["Naive"])


def get_naive_db_connection():
    """
    Create a NEW database connection for every request.
    ANTI-PATTERN: No connection pooling - intentionally inefficient.
    """
    try:
        # Parse DATABASE_URL to extract connection parameters
        # Format: postgresql://user:password@host:port/database
        db_url = settings.DATABASE_URL.replace("postgresql://", "")
        user_pass, host_db = db_url.split("@")
        user, password = user_pass.split(":")
        host_port, database = host_db.split("/")
        host, port = host_port.split(":")
        
        conn = psycopg2.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        return conn
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database connection failed: {str(e)}")


@router.get("/user/{user_id}", response_model=List[Dict[str, Any]])
def get_user_transactions_naive(user_id: int):
    """
    Get all transactions for a user - NAIVE implementation.
    
    Performance bottlenecks:
    - Creates new connection per request (no pooling)
    - SELECT * on unindexed column (user_id)
    - Fetches all rows into memory at once
    - No pagination
    - No caching
    
    Args:
        user_id: The user ID to query
        
    Returns:
        List of transaction dictionaries
    """
    conn = None
    cursor = None
    
    try:
        # ANTI-PATTERN 1: New connection per request
        conn = get_naive_db_connection()
        
        # ANTI-PATTERN 2: Use dict cursor (slower than tuple cursor)
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        
        # ANTI-PATTERN 3: SELECT * on unindexed column
        query = "SELECT * FROM transactions WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        
        # ANTI-PATTERN 4: Fetch all rows at once (no streaming)
        rows = cursor.fetchall()
        
        # Convert to list of dicts (RealDictCursor already returns dicts)
        result = [dict(row) for row in rows]
        
        return result
        
    except psycopg2.Error as e:
        raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")
    
    finally:
        # Clean up resources
        if cursor:
            cursor.close()
        if conn:
            conn.close()
