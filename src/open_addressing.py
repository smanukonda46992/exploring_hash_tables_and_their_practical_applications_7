"""
Open Addressing Hash Table Implementation
Demonstrates collision resolution using probing techniques.

This implementation covers:
- Linear Probing
- Quadratic Probing
- Double Hashing
- Performance comparison
- Tombstone handling for deletions
"""

from typing import Any, Optional, List, Tuple
from enum import Enum
import time
import random


class SlotState(Enum):
    """State of a slot in open addressing hash table."""
    EMPTY = 0      # Never used
    OCCUPIED = 1   # Currently holds a value
    DELETED = 2    # Tombstone - was deleted


class OpenAddressingHashTable:
    """
    Hash Table using Open Addressing for collision resolution.
    
    All elements are stored directly in the table array.
    When a collision occurs, we probe for the next available slot.
    
    Advantages:
    - Better cache performance (contiguous memory)
    - No pointer overhead
    - More memory efficient for small values
    
    Disadvantages:
    - Performance degrades rapidly as load factor → 1
    - Clustering problems (especially with linear probing)
    - Deletion requires tombstones
    - Cannot exceed load factor of 1.0
    
    Supports three probing strategies:
    - Linear Probing: h(k,i) = (h(k) + i) mod m
    - Quadratic Probing: h(k,i) = (h(k) + c1*i + c2*i²) mod m
    - Double Hashing: h(k,i) = (h1(k) + i*h2(k)) mod m
    """
    
    def __init__(self, initial_capacity: int = 16, 
                 probing_strategy: str = "linear",
                 load_factor_threshold: float = 0.7):
        """
        Initialize the hash table.
        
        Args:
            initial_capacity: Initial number of slots
            probing_strategy: "linear", "quadratic", or "double"
            load_factor_threshold: When to resize (default 0.7)
        """
        self.capacity = initial_capacity
        self.size = 0
        self.probing_strategy = probing_strategy
        self.load_factor_threshold = load_factor_threshold
        
        # Parallel arrays for keys, values, and states
        self.keys: List[Any] = [None] * self.capacity
        self.values: List[Any] = [None] * self.capacity
        self.states: List[SlotState] = [SlotState.EMPTY] * self.capacity
        
        # Statistics
        self.total_insertions = 0
        self.total_probes = 0
        self.total_collisions = 0
        self.resize_count = 0
        self.max_probe_sequence = 0
    
    def _hash1(self, key: Any) -> int:
        """Primary hash function."""
        h = hash(key)
        h ^= (h >> 16)
        return h % self.capacity
    
    def _hash2(self, key: Any) -> int:
        """Secondary hash function for double hashing."""
        h = hash(key)
        # Must never return 0, and should be relatively prime to capacity
        return 1 + (h % (self.capacity - 1))
    
    def _probe(self, key: Any, i: int) -> int:
        """
        Calculate probe position based on probing strategy.
        
        Args:
            key: Key being probed
            i: Probe number (0, 1, 2, ...)
            
        Returns:
            Slot index for probe i
        """
        h1 = self._hash1(key)
        
        if self.probing_strategy == "linear":
            # Linear probing: h(k,i) = (h(k) + i) mod m
            return (h1 + i) % self.capacity
        
        elif self.probing_strategy == "quadratic":
            # Quadratic probing: h(k,i) = (h(k) + i + i²) mod m
            # Using c1=1, c2=1 for simplicity
            return (h1 + i + i * i) % self.capacity
        
        elif self.probing_strategy == "double":
            # Double hashing: h(k,i) = (h1(k) + i*h2(k)) mod m
            h2 = self._hash2(key)
            return (h1 + i * h2) % self.capacity
        
        else:
            raise ValueError(f"Unknown probing strategy: {self.probing_strategy}")
    
    @property
    def load_factor(self) -> float:
        """Calculate current load factor."""
        return self.size / self.capacity
    
    def insert(self, key: Any, value: Any) -> bool:
        """
        Insert or update a key-value pair.
        
        Time Complexity:
        - Average: O(1/(1-α)) where α is load factor
        - Worst: O(n) when table is nearly full
        
        Args:
            key: Key to insert
            value: Value associated with key
            
        Returns:
            True if inserted, False if table full (shouldn't happen with resize)
        """
        # Check if resize needed
        if self.load_factor >= self.load_factor_threshold:
            self._resize()
        
        self.total_insertions += 1
        first_deleted_index = -1
        
        for i in range(self.capacity):
            index = self._probe(key, i)
            
            if i > 0:
                self.total_collisions += 1
            
            state = self.states[index]
            
            if state == SlotState.EMPTY:
                # Found empty slot
                if first_deleted_index != -1:
                    index = first_deleted_index
                
                self.keys[index] = key
                self.values[index] = value
                self.states[index] = SlotState.OCCUPIED
                self.size += 1
                self.total_probes += i + 1
                self.max_probe_sequence = max(self.max_probe_sequence, i + 1)
                return True
            
            elif state == SlotState.DELETED:
                # Remember first deleted slot for potential insertion
                if first_deleted_index == -1:
                    first_deleted_index = index
            
            elif state == SlotState.OCCUPIED and self.keys[index] == key:
                # Key already exists, update value
                self.values[index] = value
                self.total_probes += i + 1
                return True
        
        # Table full (shouldn't reach here with proper resizing)
        return False
    
    def get(self, key: Any) -> Optional[Any]:
        """
        Retrieve value for a key.
        
        Time Complexity:
        - Average: O(1/(1-α))
        - Worst: O(n)
        
        Args:
            key: Key to search for
            
        Returns:
            Value if found, None otherwise
        """
        for i in range(self.capacity):
            index = self._probe(key, i)
            state = self.states[index]
            
            if state == SlotState.EMPTY:
                # Key not found (reached empty slot)
                return None
            
            if state == SlotState.OCCUPIED and self.keys[index] == key:
                return self.values[index]
            
            # Continue probing past DELETED slots
        
        return None
    
    def delete(self, key: Any) -> bool:
        """
        Delete a key-value pair using tombstone.
        
        Time Complexity: O(1/(1-α)) average
        
        Args:
            key: Key to delete
            
        Returns:
            True if deleted, False if not found
        """
        for i in range(self.capacity):
            index = self._probe(key, i)
            state = self.states[index]
            
            if state == SlotState.EMPTY:
                return False
            
            if state == SlotState.OCCUPIED and self.keys[index] == key:
                # Mark as deleted (tombstone)
                self.states[index] = SlotState.DELETED
                self.keys[index] = None
                self.values[index] = None
                self.size -= 1
                return True
        
        return False
    
    def contains(self, key: Any) -> bool:
        """Check if key exists."""
        return self.get(key) is not None
    
    def _resize(self) -> None:
        """Double capacity and rehash all elements."""
        self.resize_count += 1
        old_keys = self.keys
        old_values = self.values
        old_states = self.states
        
        self.capacity *= 2
        self.keys = [None] * self.capacity
        self.values = [None] * self.capacity
        self.states = [SlotState.EMPTY] * self.capacity
        self.size = 0
        
        # Rehash all occupied slots
        for i in range(len(old_keys)):
            if old_states[i] == SlotState.OCCUPIED:
                self.insert(old_keys[i], old_values[i])
    
    def get_statistics(self) -> dict:
        """Get performance statistics."""
        occupied = sum(1 for s in self.states if s == SlotState.OCCUPIED)
        deleted = sum(1 for s in self.states if s == SlotState.DELETED)
        empty = sum(1 for s in self.states if s == SlotState.EMPTY)
        
        return {
            "size": self.size,
            "capacity": self.capacity,
            "load_factor": self.load_factor,
            "probing_strategy": self.probing_strategy,
            "total_insertions": self.total_insertions,
            "total_collisions": self.total_collisions,
            "collision_rate": self.total_collisions / max(1, self.total_insertions),
            "avg_probes_per_insert": self.total_probes / max(1, self.total_insertions),
            "max_probe_sequence": self.max_probe_sequence,
            "resize_count": self.resize_count,
            "occupied_slots": occupied,
            "deleted_slots": deleted,
            "empty_slots": empty,
        }
    
    def visualize(self, max_slots: int = 30) -> None:
        """Print visual representation of the hash table."""
        print(f"\nHash Table (Open Addressing - {self.probing_strategy})")
        print(f"Size: {self.size}, Capacity: {self.capacity}, Load Factor: {self.load_factor:.2f}")
        print("-" * 50)
        
        for i in range(min(self.capacity, max_slots)):
            state = self.states[i]
            if state == SlotState.OCCUPIED:
                print(f"[{i:3d}]: {self.keys[i]} = {self.values[i]}")
            elif state == SlotState.DELETED:
                print(f"[{i:3d}]: <DELETED>")
            else:
                print(f"[{i:3d}]: Empty")
        
        if self.capacity > max_slots:
            print(f"... ({self.capacity - max_slots} more slots)")
    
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


class ClusteringAnalyzer:
    """Analyze clustering behavior of different probing strategies."""
    
    @staticmethod
    def measure_clustering(ht: OpenAddressingHashTable) -> dict:
        """
        Measure clustering in the hash table.
        
        Returns:
            Dictionary with clustering metrics
        """
        # Find clusters (consecutive occupied slots)
        clusters = []
        current_cluster = 0
        
        for state in ht.states:
            if state == SlotState.OCCUPIED:
                current_cluster += 1
            else:
                if current_cluster > 0:
                    clusters.append(current_cluster)
                current_cluster = 0
        
        if current_cluster > 0:
            clusters.append(current_cluster)
        
        return {
            "num_clusters": len(clusters),
            "max_cluster_size": max(clusters) if clusters else 0,
            "avg_cluster_size": sum(clusters) / len(clusters) if clusters else 0,
            "total_clustered_slots": sum(c for c in clusters if c > 1),
        }


class ProbingStrategyComparison:
    """Compare different probing strategies."""
    
    @staticmethod
    def compare_strategies(n_elements: int = 5000, load_factor: float = 0.7):
        """
        Compare linear, quadratic, and double hashing.
        
        Args:
            n_elements: Number of elements to insert
            load_factor: Target load factor
        """
        print("\n" + "="*70)
        print(f"PROBING STRATEGY COMPARISON")
        print(f"Inserting {n_elements} elements, target load factor: {load_factor}")
        print("="*70)
        
        strategies = ["linear", "quadratic", "double"]
        results = {}
        
        # Generate same keys for all strategies
        random.seed(42)
        keys = [f"key_{random.randint(0, n_elements * 10)}" for _ in range(n_elements)]
        
        for strategy in strategies:
            capacity = int(n_elements / load_factor)
            ht = OpenAddressingHashTable(
                initial_capacity=capacity,
                probing_strategy=strategy,
                load_factor_threshold=1.0  # Don't resize
            )
            
            start_time = time.perf_counter()
            for i, key in enumerate(keys):
                ht.insert(key, i)
            insert_time = time.perf_counter() - start_time
            
            stats = ht.get_statistics()
            clustering = ClusteringAnalyzer.measure_clustering(ht)
            
            results[strategy] = {
                **stats,
                **clustering,
                "insert_time_ms": insert_time * 1000,
            }
        
        # Print comparison table
        print(f"\n{'Metric':<25} {'Linear':<15} {'Quadratic':<15} {'Double':<15}")
        print("-" * 70)
        
        metrics = [
            ("Avg Probes/Insert", "avg_probes_per_insert"),
            ("Max Probe Sequence", "max_probe_sequence"),
            ("Collision Rate (%)", "collision_rate"),
            ("Max Cluster Size", "max_cluster_size"),
            ("Avg Cluster Size", "avg_cluster_size"),
            ("Insert Time (ms)", "insert_time_ms"),
        ]
        
        for label, key in metrics:
            values = []
            for strategy in strategies:
                val = results[strategy][key]
                if key == "collision_rate":
                    val *= 100
                values.append(val)
            
            print(f"{label:<25} {values[0]:<15.2f} {values[1]:<15.2f} {values[2]:<15.2f}")
        
        # Determine best strategy
        print("\nAnalysis:")
        print("- Linear Probing: Simplest, but suffers from PRIMARY CLUSTERING")
        print("- Quadratic Probing: Reduces primary clustering, but has SECONDARY CLUSTERING")
        print("- Double Hashing: Best distribution, minimal clustering, but slightly more computation")


class LoadFactorAnalysis:
    """Analyze open addressing performance at different load factors."""
    
    @staticmethod
    def analyze():
        """Analyze how open addressing performance degrades with load factor."""
        print("\n" + "="*70)
        print("LOAD FACTOR ANALYSIS - Open Addressing (Linear Probing)")
        print("="*70)
        
        n_elements = 5000
        load_factors = [0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]
        
        print(f"\nInserting {n_elements} elements at various load factors:\n")
        print(f"{'Load Factor':<12} {'Avg Probes':<12} {'Max Probes':<12} {'Collision %':<12} {'Time (ms)':<12}")
        print("-" * 60)
        
        for lf in load_factors:
            capacity = int(n_elements / lf)
            ht = OpenAddressingHashTable(
                initial_capacity=capacity,
                probing_strategy="linear",
                load_factor_threshold=1.0
            )
            
            keys = [f"key_{i}_{random.randint(0, 1000)}" for i in range(n_elements)]
            
            start = time.perf_counter()
            for i, key in enumerate(keys):
                ht.insert(key, i)
            elapsed = time.perf_counter() - start
            
            stats = ht.get_statistics()
            print(f"{lf:<12.2f} {stats['avg_probes_per_insert']:<12.2f} "
                  f"{stats['max_probe_sequence']:<12} {stats['collision_rate']*100:<11.1f}% "
                  f"{elapsed*1000:<10.2f}")
        
        print("\n→ Notice how performance DEGRADES EXPONENTIALLY as load factor approaches 1.0!")
        print("→ This is why open addressing tables typically resize at α = 0.7")


if __name__ == "__main__":
    print("="*70)
    print("OPEN ADDRESSING HASH TABLE DEMONSTRATION")
    print("="*70)
    
    # Demo 1: Basic operations with linear probing
    print("\n1. BASIC OPERATIONS (Linear Probing):")
    ht = OpenAddressingHashTable(initial_capacity=11, probing_strategy="linear")
    
    test_data = [
        ("apple", 1.50),
        ("banana", 0.75),
        ("cherry", 2.00),
        ("date", 3.50),
        ("elderberry", 4.00),
    ]
    
    print("\nInserting items:")
    for key, value in test_data:
        ht.insert(key, value)
        print(f"  Inserted: {key} = ${value}")
    
    ht.visualize()
    
    # Demo 2: Deletion with tombstones
    print("\n2. DELETION WITH TOMBSTONES:")
    print(f"  Before deletion: 'banana' = {ht.get('banana')}")
    ht.delete("banana")
    print("  Deleted 'banana'")
    print(f"  After deletion: 'banana' = {ht.get('banana')}")
    ht.visualize()
    
    # Demo 3: Compare probing strategies
    print("\n3. PROBING STRATEGY COMPARISON:")
    for strategy in ["linear", "quadratic", "double"]:
        ht = OpenAddressingHashTable(initial_capacity=11, probing_strategy=strategy)
        for key, value in test_data:
            ht.insert(key, value)
        stats = ht.get_statistics()
        print(f"  {strategy.capitalize():12}: Avg probes = {stats['avg_probes_per_insert']:.2f}, "
              f"Max probe = {stats['max_probe_sequence']}")
    
    # Demo 4: Detailed probing comparison
    ProbingStrategyComparison.compare_strategies(n_elements=5000, load_factor=0.7)
    
    # Demo 5: Load factor analysis
    LoadFactorAnalysis.analyze()
    
    # Demo 6: Statistics
    print("\n" + "="*70)
    print("DETAILED STATISTICS")
    print("="*70)
    
    ht = OpenAddressingHashTable(probing_strategy="double")
    for i in range(1000):
        ht.insert(f"key_{i}", i)
    
    stats = ht.get_statistics()
    print("\nDouble Hashing with 1000 elements:")
    for key, value in stats.items():
        if isinstance(value, float):
            print(f"  {key}: {value:.4f}")
        else:
            print(f"  {key}: {value}")
