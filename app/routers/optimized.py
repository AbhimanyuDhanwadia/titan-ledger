"""
Optimized Router - High-Performance Implementation
This router uses best practices for production-grade APIs:
- Connection pooling (asyncpg)
- Async/await for non-blocking I/O
- Indexed database queries
- Efficient result handling
"""
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException
import asyncpg

# Import the database module to access the global pool variable
import app.core.database as db

router = APIRouter(tags=["Optimized"])


@router.get("/user/{user_id}", response_model=List[Dict[str, Any]])
async def get_user_transactions_optimized(user_id: int):
    """
    Get all transactions for a user - OPTIMIZED implementation.
    
    Performance improvements over naive version:
    - Uses connection pool (no new connection per request)
    - Async/await for non-blocking I/O
    - Queries indexed column (user_id has B-tree index)
    - Uses asyncpg (faster than psycopg2)
    
    Args:
        user_id: The user ID to query
        
    Returns:
        List of transaction dictionaries
    """
    # Check if pool is initialized by accessing the module's global pool
    if db.pool is None:
        raise HTTPException(
            status_code=503,
            detail="Database pool not initialized. Service unavailable."
        )
    
    try:
        # Acquire connection from pool (reuses existing connection)
        # Access pool via the database module to get the global variable
        async with db.pool.acquire() as conn:
            # Execute query with parameterized placeholder ($1)
            # This query will use the idx_transactions_user_id index
            query = "SELECT * FROM transactions WHERE user_id = $1"
            rows = await conn.fetch(query, user_id)
            
            # Convert asyncpg.Record objects to dictionaries
            result = [dict(row) for row in rows]
            
            return result
            
    except asyncpg.PostgresError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database query failed: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {str(e)}"
        )
