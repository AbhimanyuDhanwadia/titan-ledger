"""
Locust Load Testing for Titan-Ledger Optimized API
This test simulates high-concurrency users querying the optimized endpoint
to demonstrate excellent performance under heavy load.
"""
import random
from locust import HttpUser, task, between


class OptimizedUser(HttpUser):
    """
    Simulates a user making requests to the optimized API endpoint.
    
    This will demonstrate the performance improvements of:
    - Connection pooling (10-20 reused connections)
    - Async/await non-blocking I/O
    - B-tree indexed queries on user_id
    - asyncpg high-performance driver
    """
    
    # Wait between 0.1 and 0.5 seconds between requests
    # MUCH more aggressive than naive (0.5-2.0s) to stress test
    wait_time = between(0.1, 0.5)
    
    @task
    def get_user_history_optimized(self):
        """
        Request transaction history for a random user - OPTIMIZED version.
        
        CRITICAL: The 'name' parameter groups all user_id requests together
        in the Locust report, preventing endpoint explosion.
        """
        # Generate random user_id from the seeded range
        user_id = random.randint(1, 100_000)
        
        # Make the request with grouped naming
        self.client.get(
            f"/api/v1/optimized/user/{user_id}",
            name="/optimized/user/[id]"  # Groups all user IDs under one endpoint
        )
