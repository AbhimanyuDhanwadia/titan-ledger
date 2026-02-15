"""
Locust Load Testing for Titan-Ledger Naive API
This test simulates concurrent users querying the naive endpoint
to demonstrate poor performance under load.
"""
import random
from locust import HttpUser, task, between


class NaiveUser(HttpUser):
    """
    Simulates a user making requests to the naive API endpoint.
    
    This will demonstrate the performance issues of:
    - Creating new DB connections per request
    - Querying unindexed columns
    - No connection pooling
    - Synchronous blocking I/O
    """
    
    # Wait between 0.5 and 2 seconds between requests
    wait_time = between(0.5, 2.0)
    
    @task
    def get_user_history(self):
        """
        Request transaction history for a random user.
        
        CRITICAL: The 'name' parameter groups all user_id requests together
        in the Locust report, preventing endpoint explosion.
        """
        # Generate random user_id from the seeded range
        user_id = random.randint(1, 100_000)
        
        # Make the request with grouped naming
        self.client.get(
            f"/api/v1/naive/user/{user_id}",
            name="/naive/user/[id]"  # Groups all user IDs under one endpoint
        )
