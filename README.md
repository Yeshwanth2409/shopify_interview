# Cache Manager

## Technical Challenge

Create an in-memory cache manager in Python that stores key-value pairs with support for expiration (TTL), eviction policies, and basic statistics.

Your cache should behave like a simplified Redis — store values by key, retrieve them, and automatically expire entries after a configurable time-to-live (TTL). Expose the cache as an HTTP API running at `localhost:8080` or as a Python class with a clean interface.

### API Endpoints (if HTTP)

- **PUT /cache/<key>** — Store a value with an optional TTL (in seconds). Accepts JSON body: `{"value": "...", "ttl": 60}`.
- **GET /cache/<key>** — Retrieve the value for a key. Return `404` if the key doesn't exist or has expired.
- **DELETE /cache/<key>** — Remove a key from the cache.
- **GET /cache/stats** — Return cache statistics: total keys, hits, misses, and evictions.

### Requirements

- Support TTL (time-to-live) per key — expired keys should not be returned.
- Implement at least one eviction policy (e.g., LRU — Least Recently Used) when the cache reaches a configurable max size.
- Track cache hits and misses.
- Handle edge cases: overwriting existing keys, accessing expired keys, deleting non-existent keys.
- Thread-safe operations.

### Setup

- Clone your repository to your local machine
  - `git clone git@github.com:YourOrg/cache-manager-challenge.git`
- Create a new branch to complete the challenge in
  - `git checkout -b development`
- Write the code to complete the challenge in Python
- Commit your code that you've written
  - `git add .`
  - `git commit -m 'challenge complete'`
- Push your code to your repository
  - `git push -u origin development`
