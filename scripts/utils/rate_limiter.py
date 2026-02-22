import time
import random

class RateLimiter:
    """
    Smart rate limiter to avoid getting banned by Jumia
    
    Features:
    - Random delays (2-5 seconds) to look human
    - Tracks request history
    - Enforces max requests per minute
    """
    
    def __init__(self, min_delay=2, max_delay=5, max_per_minute=10):
        self.min_delay = min_delay
        self.max_delay = max_delay
        self.max_per_minute = max_per_minute
        self.last_request_time = 0
        self.request_times = []  # Track last minute of requests
    
    def wait(self):
        """Wait appropriate time before next request"""
        
        current_time = time.time()
        
        # Clean old requests (older than 60 seconds)
        self.request_times = [t for t in self.request_times if current_time - t < 60]
        
        # Check if we've hit per-minute limit
        if len(self.request_times) >= self.max_per_minute:
            oldest_request = min(self.request_times)
            wait_time = 60 - (current_time - oldest_request)
            
            if wait_time > 0:
                print(f"⏸️  Rate limit reached ({self.max_per_minute} req/min). Pausing {wait_time:.1f}s...")
                time.sleep(wait_time)
                current_time = time.time()
        
        # Random delay to look human
        elapsed_since_last = current_time - self.last_request_time
        delay = random.uniform(self.min_delay, self.max_delay)
        
        if elapsed_since_last < delay:
            sleep_time = delay - elapsed_since_last
            time.sleep(sleep_time)
        
        # Record this request
        self.last_request_time = time.time()
        self.request_times.append(self.last_request_time)
    
    def get_stats(self):
        """Get current rate limit statistics"""
        current_time = time.time()
        recent_requests = [t for t in self.request_times if current_time - t < 60]
        
        return {
            'requests_last_minute': len(recent_requests),
            'requests_remaining': self.max_per_minute - len(recent_requests),
            'avg_delay': (self.min_delay + self.max_delay) / 2
        }


# Test the rate limiter
if __name__ == "__main__":
    print("🧪 Testing Rate Limiter\n")
    
    limiter = RateLimiter(min_delay=1, max_delay=2, max_per_minute=5)
    
    print("Simulating 12 requests (should pause after 5th)...\n")
    
    start_time = time.time()
    
    for i in range(12):
        request_start = time.time()
        limiter.wait()
        request_time = time.time() - request_start
        
        stats = limiter.get_stats()
        
        print(f"Request {i+1:2d}: waited {request_time:.2f}s | "
              f"Last minute: {stats['requests_last_minute']}/{limiter.max_per_minute} | "
              f"Remaining: {stats['requests_remaining']}")
    
    total_time = time.time() - start_time
    
    print(f"\n✅ Completed 12 requests in {total_time:.1f} seconds")
    print(f"   Average: {total_time/12:.2f}s per request")
    print(f"   Expected minimum: ~{12 * limiter.min_delay:.0f}s (observed: {total_time:.1f}s)")