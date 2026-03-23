"""
Hash Functions Module
Demonstrates various hash function designs, their characteristics, and impact on performance.

This module covers:
- Division method
- Multiplication method  
- Universal hashing
- Examples of good vs poor hash functions
"""

import random
import math
from typing import Any, Callable, List, Tuple


class HashFunctionExamples:
    """
    Demonstrates different hash function designs and their characteristics.
    """
    
    def __init__(self, table_size: int = 101):
        """
        Initialize with a table size (preferably prime for better distribution).
        
        Args:
            table_size: Size of the hash table (default 101, a prime number)
        """
        self.table_size = table_size
        # For universal hashing
        self.prime = self._next_prime(table_size * 10)
        self.a = random.randint(1, self.prime - 1)
        self.b = random.randint(0, self.prime - 1)
    
    def _next_prime(self, n: int) -> int:
        """Find the next prime number >= n."""
        def is_prime(num):
            if num < 2:
                return False
            for i in range(2, int(math.sqrt(num)) + 1):
                if num % i == 0:
                    return False
            return True
        
        while not is_prime(n):
            n += 1
        return n
    
    # ==================== GOOD HASH FUNCTIONS ====================
    
    def division_method(self, key: int) -> int:
        """
        Division Method: h(k) = k mod m
        
        Simple and fast, but requires careful choice of table size.
        Best when m is a prime not close to a power of 2.
        
        Time Complexity: O(1)
        
        Args:
            key: Integer key to hash
            
        Returns:
            Hash value in range [0, table_size)
        """
        return key % self.table_size
    
    def multiplication_method(self, key: int, A: float = 0.6180339887) -> int:
        """
        Multiplication Method: h(k) = floor(m * (k*A mod 1))
        
        Uses the golden ratio (A ≈ 0.618) for good distribution.
        Works well regardless of table size.
        
        Time Complexity: O(1)
        
        Args:
            key: Integer key to hash
            A: Constant between 0 and 1 (default: golden ratio conjugate)
            
        Returns:
            Hash value in range [0, table_size)
        """
        # Extract fractional part of k * A
        fractional_part = (key * A) % 1
        return int(self.table_size * fractional_part)
    
    def universal_hash(self, key: int) -> int:
        """
        Universal Hashing: h(k) = ((a*k + b) mod p) mod m
        
        Randomly chosen hash function from a family of functions.
        Provides probabilistic guarantees against worst-case behavior.
        
        Time Complexity: O(1)
        
        Args:
            key: Integer key to hash
            
        Returns:
            Hash value in range [0, table_size)
        """
        return ((self.a * key + self.b) % self.prime) % self.table_size
    
    def djb2_hash(self, key: str) -> int:
        """
        DJB2 Hash: A popular string hashing algorithm by Dan Bernstein.
        
        Uses bit shifting and addition for fast computation.
        Provides good distribution for string keys.
        
        Time Complexity: O(n) where n is string length
        
        Args:
            key: String key to hash
            
        Returns:
            Hash value in range [0, table_size)
        """
        hash_value = 5381
        for char in key:
            # hash * 33 + char (using bit shift: 33 = 32 + 1 = 2^5 + 1)
            hash_value = ((hash_value << 5) + hash_value) + ord(char)
        return hash_value % self.table_size
    
    def fnv1a_hash(self, key: str) -> int:
        """
        FNV-1a Hash: Fowler-Noll-Vo hash function variant.
        
        Known for good distribution and avalanche properties.
        Widely used in practice.
        
        Time Complexity: O(n) where n is string length
        
        Args:
            key: String key to hash
            
        Returns:
            Hash value in range [0, table_size)
        """
        # FNV-1a parameters for 32-bit
        FNV_PRIME = 0x01000193
        FNV_OFFSET = 0x811c9dc5
        
        hash_value = FNV_OFFSET
        for char in key:
            hash_value ^= ord(char)
            hash_value = (hash_value * FNV_PRIME) & 0xFFFFFFFF
        return hash_value % self.table_size
    
    # ==================== POOR HASH FUNCTIONS (FOR DEMONSTRATION) ====================
    
    def poor_hash_constant(self, key: Any) -> int:
        """
        POOR HASH: Always returns the same value.
        
        This is the worst possible hash function - every key collides!
        Results in O(n) performance for all operations.
        
        Args:
            key: Any key (ignored)
            
        Returns:
            Always returns 0
        """
        return 0  # All keys go to same bucket - TERRIBLE!
    
    def poor_hash_power_of_two(self, key: int, table_size: int = 256) -> int:
        """
        POOR HASH: Uses power-of-2 table size with sequential keys.
        
        When table size is a power of 2 and keys have patterns,
        distribution can be very poor.
        
        Args:
            key: Integer key
            table_size: Power of 2 (default 256)
            
        Returns:
            Hash value (with poor distribution for certain key patterns)
        """
        return key % table_size
    
    def poor_hash_first_char(self, key: str) -> int:
        """
        POOR HASH: Only uses first character of string.
        
        Ignores most of the input, leading to clustering.
        Example: "apple", "ant", "algorithm" all hash to same bucket.
        
        Args:
            key: String key
            
        Returns:
            Hash based only on first character
        """
        if not key:
            return 0
        return ord(key[0]) % self.table_size


class HashFunctionAnalyzer:
    """
    Analyzes and compares hash function performance.
    """
    
    def __init__(self, table_size: int = 101):
        self.table_size = table_size
        self.hash_funcs = HashFunctionExamples(table_size)
    
    def analyze_distribution(self, hash_func: Callable, keys: List[Any]) -> dict:
        """
        Analyze the distribution of a hash function over given keys.
        
        Args:
            hash_func: Hash function to analyze
            keys: List of keys to hash
            
        Returns:
            Dictionary with distribution statistics
        """
        buckets = [0] * self.table_size
        
        for key in keys:
            index = hash_func(key)
            buckets[index] += 1
        
        non_empty_buckets = sum(1 for b in buckets if b > 0)
        max_bucket_size = max(buckets)
        min_bucket_size = min(b for b in buckets if b > 0) if non_empty_buckets > 0 else 0
        avg_bucket_size = len(keys) / non_empty_buckets if non_empty_buckets > 0 else 0
        
        # Calculate variance (measure of uniformity)
        expected = len(keys) / self.table_size
        variance = sum((b - expected) ** 2 for b in buckets) / self.table_size
        
        # Count collisions
        total_collisions = sum(max(0, b - 1) for b in buckets)
        
        return {
            "total_keys": len(keys),
            "table_size": self.table_size,
            "non_empty_buckets": non_empty_buckets,
            "bucket_utilization": non_empty_buckets / self.table_size,
            "max_bucket_size": max_bucket_size,
            "min_bucket_size": min_bucket_size,
            "avg_bucket_size": avg_bucket_size,
            "variance": variance,
            "total_collisions": total_collisions,
            "collision_rate": total_collisions / len(keys) if keys else 0
        }
    
    def compare_hash_functions(self, keys: List[Any], 
                               hash_funcs: List[Tuple[str, Callable]]) -> None:
        """
        Compare multiple hash functions on the same set of keys.
        
        Args:
            keys: List of keys to test
            hash_funcs: List of (name, function) tuples
        """
        print(f"\n{'='*70}")
        print(f"Hash Function Comparison - {len(keys)} keys, table size {self.table_size}")
        print(f"{'='*70}")
        
        for name, func in hash_funcs:
            stats = self.analyze_distribution(func, keys)
            print(f"\n{name}:")
            print(f"  Bucket Utilization: {stats['bucket_utilization']*100:.1f}%")
            print(f"  Max Bucket Size:    {stats['max_bucket_size']}")
            print(f"  Collision Rate:     {stats['collision_rate']*100:.1f}%")
            print(f"  Variance:           {stats['variance']:.2f}")
    
    def demonstrate_clustering(self) -> None:
        """
        Demonstrate the clustering problem with poor hash functions.
        """
        print("\n" + "="*70)
        print("DEMONSTRATION: Clustering Problem")
        print("="*70)
        
        # Sequential keys (common in practice)
        sequential_keys = list(range(0, 800, 8))  # Multiples of 8
        
        # Power of 2 table size (256) - problematic with sequential keys
        power_of_2_buckets = [0] * 256
        for key in sequential_keys:
            power_of_2_buckets[key % 256] += 1
        
        # Prime table size (101) - better distribution
        prime_buckets = [0] * 101
        for key in sequential_keys:
            prime_buckets[key % 101] += 1
        
        print(f"\nKeys: Multiples of 8 from 0 to 792 ({len(sequential_keys)} keys)")
        
        print(f"\nPower-of-2 Table (size 256):")
        non_empty = sum(1 for b in power_of_2_buckets if b > 0)
        print(f"  Buckets used: {non_empty}/256 ({non_empty/256*100:.1f}%)")
        print(f"  Max collisions in one bucket: {max(power_of_2_buckets)}")
        
        print(f"\nPrime Table (size 101):")
        non_empty = sum(1 for b in prime_buckets if b > 0)
        print(f"  Buckets used: {non_empty}/101 ({non_empty/101*100:.1f}%)")
        print(f"  Max collisions in one bucket: {max(prime_buckets)}")
        
        print("\n→ Using prime table sizes helps avoid clustering with patterned keys!")


def demonstrate_avalanche_effect():
    """
    Demonstrate the avalanche effect in good vs poor hash functions.
    """
    print("\n" + "="*70)
    print("DEMONSTRATION: Avalanche Effect")
    print("="*70)
    
    hash_funcs = HashFunctionExamples(1000)
    
    test_strings = [
        ("hello", "hallo"),  # One character difference
        ("test1", "test2"),  # One digit difference
        ("abc", "abd"),      # One character difference
    ]
    
    print("\nGood hash function (DJB2) - small input change → large output change:")
    for s1, s2 in test_strings:
        h1 = hash_funcs.djb2_hash(s1)
        h2 = hash_funcs.djb2_hash(s2)
        print(f"  '{s1}' → {h1:4d}  |  '{s2}' → {h2:4d}  |  Difference: {abs(h2-h1)}")
    
    print("\nPoor hash function (first char only) - similar inputs → similar outputs:")
    for s1, s2 in test_strings:
        h1 = hash_funcs.poor_hash_first_char(s1)
        h2 = hash_funcs.poor_hash_first_char(s2)
        print(f"  '{s1}' → {h1:4d}  |  '{s2}' → {h2:4d}  |  Difference: {abs(h2-h1)}")


if __name__ == "__main__":
    # Demo 1: Basic hash function examples
    print("="*70)
    print("HASH FUNCTIONS DEMONSTRATION")
    print("="*70)
    
    hf = HashFunctionExamples(101)
    
    print("\n1. Division Method Examples:")
    for key in [42, 143, 244, 345]:
        print(f"   h({key}) = {key} mod 101 = {hf.division_method(key)}")
    
    print("\n2. Multiplication Method Examples:")
    for key in [42, 143, 244, 345]:
        print(f"   h({key}) = {hf.multiplication_method(key)}")
    
    print("\n3. String Hashing (DJB2):")
    for key in ["apple", "banana", "cherry", "date"]:
        print(f"   h('{key}') = {hf.djb2_hash(key)}")
    
    # Demo 2: Compare hash functions
    analyzer = HashFunctionAnalyzer(101)
    
    # Generate random integer keys
    random_keys = [random.randint(0, 10000) for _ in range(500)]
    
    analyzer.compare_hash_functions(
        random_keys,
        [
            ("Division Method", hf.division_method),
            ("Multiplication Method", hf.multiplication_method),
            ("Universal Hashing", hf.universal_hash),
            ("POOR: Constant Hash", hf.poor_hash_constant),
        ]
    )
    
    # Demo 3: String hash comparison
    string_keys = [f"key_{i}" for i in range(500)]
    
    analyzer.compare_hash_functions(
        string_keys,
        [
            ("DJB2 Hash", hf.djb2_hash),
            ("FNV-1a Hash", hf.fnv1a_hash),
            ("POOR: First Char Only", hf.poor_hash_first_char),
        ]
    )
    
    # Demo 4: Clustering demonstration
    analyzer.demonstrate_clustering()
    
    # Demo 5: Avalanche effect
    demonstrate_avalanche_effect()
