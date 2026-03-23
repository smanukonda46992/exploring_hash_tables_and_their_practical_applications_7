"""
Separate Chaining Hash Table Implementation
Demonstrates collision resolution using linked lists (separate chaining).

This implementation covers:
- Basic hash table with separate chaining
- Insertion, deletion, and search operations
- Performance analysis under different load factors
- Real-world use case examples
"""

from typing import Any, Optional, List, Tuple
import time
import random


class Node:
    """A node in the linked list for separate chaining."""
    
    def __init__(self, key: Any, value: Any):
        self.key = key
        self.value = value
        self.next: Optional['Node'] = None
    
    def __repr__(self):
        return f"Node({self.key}: {self.value})"


class SeparateChainingHashTable:
    """
    Hash Table using Separate Chaining for collision resolution.
    
    In separate chaining, each bucket contains a linked list of all
    key-value pairs that hash to that bucket.
    
    Advantages:
    - Simple implementation
    - Graceful degradation with high load factors
    - Easy deletion
    - Load factor can exceed 1.0
    
    Disadvantages:
    - Extra memory for pointers
    - Poor cache locality
    - Memory fragmentation
    
    Time Complexity:
    - Average case: O(1 + α) where α is the load factor
    - Worst case: O(n) when all keys hash to same bucket
    """
    
    def __init__(self, initial_capacity: int = 16, load_factor_threshold: float = 0.75):
        """
        Initialize the hash table.
        
        Args:
            initial_capacity: Initial number of buckets
            load_factor_threshold: When to resize (default 0.75)
        """
        self.capacity = initial_capacity
        self.size = 0
        self.load_factor_threshold = load_factor_threshold
        self.buckets: List[Optional[Node]] = [None] * self.capacity
        
        # Statistics tracking
        self.total_insertions = 0
        self.total_collisions = 0
        self.total_probes = 0
        self.resize_count = 0
    
    def _hash(self, key: Any) -> int:
        """
        Compute hash value for a key.
        
        Uses Python's built-in hash with bit spreading for better distribution.
        
        Args:
            key: Key to hash
            
        Returns:
            Bucket index in range [0, capacity)
        """
        h = hash(key)
        # Spread bits to improve distribution
        h ^= (h >> 16)
        return h % self.capacity
    
    @property
    def load_factor(self) -> float:
        """Calculate current load factor (n/m)."""
        return self.size / self.capacity
    
    def insert(self, key: Any, value: Any) -> None:
        """
        Insert or update a key-value pair.
        
        Time Complexity: O(1) average, O(n) worst case
        
        Args:
            key: Key to insert
            value: Value associated with the key
        """
        # Check if resize needed
        if self.load_factor >= self.load_factor_threshold:
            self._resize()
        
        index = self._hash(key)
        self.total_insertions += 1
        
        # Check if key already exists in chain
        current = self.buckets[index]
        probes = 1
        
        while current:
            probes += 1
            if current.key == key:
                # Update existing key
                current.value = value
                self.total_probes += probes
                return
            current = current.next
        
        self.total_probes += probes
        
        # Count collision if bucket not empty
        if self.buckets[index] is not None:
            self.total_collisions += 1
        
        # Insert new node at head of chain
        new_node = Node(key, value)
        new_node.next = self.buckets[index]
        self.buckets[index] = new_node
        self.size += 1
    
    def get(self, key: Any) -> Optional[Any]:
        """
        Retrieve value for a key.
        
        Time Complexity: O(1 + α) average, O(n) worst case
        
        Args:
            key: Key to search for
            
        Returns:
            Value if found, None otherwise
        """
        index = self._hash(key)
        current = self.buckets[index]
        
        while current:
            if current.key == key:
                return current.value
            current = current.next
        
        return None
    
    def delete(self, key: Any) -> bool:
        """
        Delete a key-value pair.
        
        Time Complexity: O(1 + α) average, O(n) worst case
        
        Args:
            key: Key to delete
            
        Returns:
            True if key was found and deleted, False otherwise
        """
        index = self._hash(key)
        current = self.buckets[index]
        prev = None
        
        while current:
            if current.key == key:
                if prev:
                    prev.next = current.next
                else:
                    self.buckets[index] = current.next
                self.size -= 1
                return True
            prev = current
            current = current.next
        
        return False
    
    def contains(self, key: Any) -> bool:
        """Check if key exists in hash table."""
        return self.get(key) is not None
    
    def _resize(self) -> None:
        """
        Double the capacity and rehash all elements.
        
        Time Complexity: O(n)
        """
        self.resize_count += 1
        old_buckets = self.buckets
        self.capacity *= 2
        self.buckets = [None] * self.capacity
        self.size = 0
        
        # Rehash all elements
        for bucket in old_buckets:
            current = bucket
            while current:
                self.insert(current.key, current.value)
                current = current.next
    
    def get_statistics(self) -> dict:
        """Get performance statistics."""
        # Calculate chain lengths
        chain_lengths = []
        for bucket in self.buckets:
            length = 0
            current = bucket
            while current:
                length += 1
                current = current.next
            if length > 0:
                chain_lengths.append(length)
        
        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": self.load_factor,
            "total_insertions": self.total_insertions,
            "total_collisions": self.total_collisions,
            "collision_rate": self.total_collisions / max(1, self.total_insertions),
            "avg_probes_per_insert": self.total_probes / max(1, self.total_insertions),
            "resize_count": self.resize_count,
            "max_chain_length": max(chain_lengths) if chain_lengths else 0,
            "avg_chain_length": sum(chain_lengths) / len(chain_lengths) if chain_lengths else 0,
            "empty_buckets": sum(1 for b in self.buckets if b is None),
        }
    
    def visualize(self, max_buckets: int = 20) -> None:
        """
        Print a visual representation of the hash table.
        
        Args:
            max_buckets: Maximum number of buckets to display
        """
        print(f"\nHash Table (Separate Chaining)")
        print(f"Size: {self.size}, Capacity: {self.capacity}, Load Factor: {self.load_factor:.2f}")
        print("-" * 50)
        
        for i in range(min(self.capacity, max_buckets)):
            chain = []
            current = self.buckets[i]
            while current:
                chain.append(f"({current.key}:{current.value})")
                current = current.next
            
            if chain:
                print(f"[{i:3d}]: {' -> '.join(chain)}")
            else:
                print(f"[{i:3d}]: Empty")
        
        if self.capacity > max_buckets:
            print(f"... ({self.capacity - max_buckets} more buckets)")
    
    def __len__(self):
        return self.size
    
    def __contains__(self, key):
        return self.contains(key)
    
    def __setitem__(self, key, value):
        self.insert(key, value)
    
    def __getitem__(self, key):
        value = self.get(key)
        if value is None and not self.contains(key):
            raise KeyError(key)
        return value
    
    def __delitem__(self, key):
        if not self.delete(key):
            raise KeyError(key)


class PerformanceAnalyzer:
    """Analyze performance of separate chaining at different load factors."""
    
    @staticmethod
    def benchmark_operations(n_elements: int, load_factor_limit: float = None) -> dict:
        """
        Benchmark hash table operations.
        
        Args:
            n_elements: Number of elements to insert
            load_factor_limit: If set, don't resize until this load factor
            
        Returns:
            Performance statistics
        """
        if load_factor_limit:
            # Create table with fixed size to achieve desired load factor
            capacity = max(1, int(n_elements / load_factor_limit))
            ht = SeparateChainingHashTable(initial_capacity=capacity, load_factor_threshold=100.0)
        else:
            ht = SeparateChainingHashTable()
        
        # Generate random keys
        keys = [f"key_{random.randint(0, n_elements * 10)}" for _ in range(n_elements)]
        
        # Benchmark insertions
        start_time = time.perf_counter()
        for i, key in enumerate(keys):
            ht.insert(key, i)
        insert_time = time.perf_counter() - start_time
        
        # Benchmark successful searches
        search_keys = random.sample(keys, min(1000, len(keys)))
        start_time = time.perf_counter()
        for key in search_keys:
            ht.get(key)
        search_time = time.perf_counter() - start_time
        
        # Benchmark unsuccessful searches
        miss_keys = [f"miss_{i}" for i in range(1000)]
        start_time = time.perf_counter()
        for key in miss_keys:
            ht.get(key)
        miss_time = time.perf_counter() - start_time
        
        stats = ht.get_statistics()
        stats["insert_time_ms"] = insert_time * 1000
        stats["search_time_ms"] = search_time * 1000
        stats["miss_time_ms"] = miss_time * 1000
        stats["insert_per_second"] = n_elements / insert_time
        
        return stats
    
    @staticmethod
    def analyze_load_factors():
        """Analyze performance across different load factors."""
        print("\n" + "="*70)
        print("LOAD FACTOR ANALYSIS - Separate Chaining")
        print("="*70)
        
        n_elements = 10000
        load_factors = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
        
        print(f"\nInserting {n_elements} elements at various load factors:\n")
        print(f"{'Load Factor':<12} {'Max Chain':<10} {'Avg Chain':<10} {'Collisions':<12} {'Insert Time':<12}")
        print("-" * 56)
        
        for lf in load_factors:
            stats = PerformanceAnalyzer.benchmark_operations(n_elements, lf)
            print(f"{lf:<12.2f} {stats['max_chain_length']:<10} {stats['avg_chain_length']:<10.2f} "
                  f"{stats['collision_rate']*100:<11.1f}% {stats['insert_time_ms']:<10.2f}ms")


# Real-world example: Simple Cache Implementation
class LRUCache:
    """
    Simple LRU Cache using separate chaining hash table.
    
    Demonstrates practical application of hash tables in caching.
    """
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = SeparateChainingHashTable()
        self.access_order = []  # Simple LRU tracking
    
    def get(self, key: Any) -> Optional[Any]:
        """Get item from cache, updating access order."""
        value = self.cache.get(key)
        if value is not None:
            # Move to end (most recently used)
            if key in self.access_order:
                self.access_order.remove(key)
            self.access_order.append(key)
        return value
    
    def put(self, key: Any, value: Any) -> None:
        """Put item in cache, evicting LRU if necessary."""
        if self.cache.contains(key):
            self.access_order.remove(key)
        elif len(self.cache) >= self.capacity:
            # Evict least recently used
            lru_key = self.access_order.pop(0)
            self.cache.delete(lru_key)
        
        self.cache.insert(key, value)
        self.access_order.append(key)


if __name__ == "__main__":
    print("="*70)
    print("SEPARATE CHAINING HASH TABLE DEMONSTRATION")
    print("="*70)
    
    # Basic usage demonstration
    print("\n1. BASIC OPERATIONS:")
    ht = SeparateChainingHashTable(initial_capacity=8)
    
    # Insert some values
    test_data = [
        ("apple", 1.50),
        ("banana", 0.75),
        ("cherry", 2.00),
        ("date", 3.50),
        ("elderberry", 4.00),
        ("fig", 2.25),
        ("grape", 1.80),
        ("honeydew", 5.00),
    ]
    
    print("\nInserting items:")
    for key, value in test_data:
        ht.insert(key, value)
        print(f"  Inserted: {key} = ${value}")
    
    ht.visualize()
    
    # Search operations
    print("\n2. SEARCH OPERATIONS:")
    search_keys = ["apple", "cherry", "kiwi"]
    for key in search_keys:
        result = ht.get(key)
        if result:
            print(f"  Found: {key} = ${result}")
        else:
            print(f"  Not found: {key}")
    
    # Delete operations
    print("\n3. DELETE OPERATIONS:")
    ht.delete("banana")
    print("  Deleted: banana")
    print(f"  'banana' in table: {ht.contains('banana')}")
    
    # Statistics
    print("\n4. PERFORMANCE STATISTICS:")
    stats = ht.get_statistics()
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")
    
    # Load factor analysis
    PerformanceAnalyzer.analyze_load_factors()
    
    # Cache example
    print("\n" + "="*70)
    print("REAL-WORLD APPLICATION: LRU Cache")
    print("="*70)
    
    cache = LRUCache(capacity=3)
    
    print("\nSimulating cache operations:")
    operations = [
        ("put", "user:1", {"name": "Alice"}),
        ("put", "user:2", {"name": "Bob"}),
        ("put", "user:3", {"name": "Charlie"}),
        ("get", "user:1", None),
        ("put", "user:4", {"name": "David"}),  # Evicts user:2 (LRU)
        ("get", "user:2", None),  # Should be None (evicted)
    ]
    
    for op, key, value in operations:
        if op == "put":
            cache.put(key, value)
            print(f"  PUT {key}: {value}")
        else:
            result = cache.get(key)
            print(f"  GET {key}: {result}")
