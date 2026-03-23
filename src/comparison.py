"""
Comprehensive Comparison: Open Addressing vs Separate Chaining
Demonstrates performance differences, trade-offs, and recommendations.

This module covers:
- Side-by-side performance comparison
- Memory usage analysis
- Real-world application scenarios
- When to use each strategy
"""

import time
import random
import sys
from typing import List, Dict, Any
from separate_chaining import SeparateChainingHashTable
from open_addressing import OpenAddressingHashTable


class ComprehensiveComparison:
    """
    Compare Open Addressing and Separate Chaining hash tables.
    """
    
    def __init__(self, n_elements: int = 10000):
        self.n_elements = n_elements
        self.test_keys = [f"key_{random.randint(0, n_elements * 10)}" for _ in range(n_elements)]
    
    def benchmark_insertions(self) -> Dict[str, Dict]:
        """Benchmark insertion performance."""
        results = {}
        
        # Separate Chaining
        sc_ht = SeparateChainingHashTable()
        start = time.perf_counter()
        for i, key in enumerate(self.test_keys):
            sc_ht.insert(key, i)
        sc_time = time.perf_counter() - start
        results["Separate Chaining"] = {
            "time_ms": sc_time * 1000,
            "ops_per_sec": self.n_elements / sc_time,
            **sc_ht.get_statistics()
        }
        
        # Open Addressing - Linear Probing
        oa_linear = OpenAddressingHashTable(probing_strategy="linear")
        start = time.perf_counter()
        for i, key in enumerate(self.test_keys):
            oa_linear.insert(key, i)
        oa_time = time.perf_counter() - start
        results["Open Addressing (Linear)"] = {
            "time_ms": oa_time * 1000,
            "ops_per_sec": self.n_elements / oa_time,
            **oa_linear.get_statistics()
        }
        
        # Open Addressing - Double Hashing
        oa_double = OpenAddressingHashTable(probing_strategy="double")
        start = time.perf_counter()
        for i, key in enumerate(self.test_keys):
            oa_double.insert(key, i)
        oa_time = time.perf_counter() - start
        results["Open Addressing (Double)"] = {
            "time_ms": oa_time * 1000,
            "ops_per_sec": self.n_elements / oa_time,
            **oa_double.get_statistics()
        }
        
        return results
    
    def benchmark_searches(self) -> Dict[str, Dict]:
        """Benchmark search performance."""
        results = {}
        
        # Prepare hash tables
        sc_ht = SeparateChainingHashTable()
        oa_linear = OpenAddressingHashTable(probing_strategy="linear")
        oa_double = OpenAddressingHashTable(probing_strategy="double")
        
        for i, key in enumerate(self.test_keys):
            sc_ht.insert(key, i)
            oa_linear.insert(key, i)
            oa_double.insert(key, i)
        
        # Select random keys for search
        search_keys = random.sample(self.test_keys, min(5000, len(self.test_keys)))
        
        # Benchmark successful searches
        for name, ht in [("Separate Chaining", sc_ht), 
                         ("Open Addressing (Linear)", oa_linear),
                         ("Open Addressing (Double)", oa_double)]:
            start = time.perf_counter()
            for key in search_keys:
                ht.get(key)
            elapsed = time.perf_counter() - start
            
            results[name] = {
                "search_time_ms": elapsed * 1000,
                "searches_per_sec": len(search_keys) / elapsed,
            }
        
        # Benchmark unsuccessful searches
        miss_keys = [f"miss_{i}" for i in range(5000)]
        for name, ht in [("Separate Chaining", sc_ht), 
                         ("Open Addressing (Linear)", oa_linear),
                         ("Open Addressing (Double)", oa_double)]:
            start = time.perf_counter()
            for key in miss_keys:
                ht.get(key)
            elapsed = time.perf_counter() - start
            results[name]["miss_time_ms"] = elapsed * 1000
        
        return results
    
    def benchmark_deletions(self) -> Dict[str, Dict]:
        """Benchmark deletion performance."""
        results = {}
        
        # Prepare hash tables
        sc_ht = SeparateChainingHashTable()
        oa_linear = OpenAddressingHashTable(probing_strategy="linear")
        oa_double = OpenAddressingHashTable(probing_strategy="double")
        
        for i, key in enumerate(self.test_keys):
            sc_ht.insert(key, i)
            oa_linear.insert(key, i)
            oa_double.insert(key, i)
        
        # Select keys to delete
        delete_keys = random.sample(self.test_keys, min(2000, len(self.test_keys)))
        
        for name, ht in [("Separate Chaining", sc_ht), 
                         ("Open Addressing (Linear)", oa_linear),
                         ("Open Addressing (Double)", oa_double)]:
            start = time.perf_counter()
            for key in delete_keys:
                ht.delete(key)
            elapsed = time.perf_counter() - start
            
            results[name] = {
                "delete_time_ms": elapsed * 1000,
                "deletes_per_sec": len(delete_keys) / elapsed,
            }
        
        return results
    
    def estimate_memory_usage(self) -> Dict[str, Dict]:
        """
        Estimate memory usage for both strategies.
        
        Note: This is an approximation based on typical implementation overhead.
        """
        results = {}
        
        # Assume 8-byte pointers (64-bit system)
        pointer_size = 8
        
        # Separate Chaining memory:
        # - Base array: capacity * pointer_size
        # - Each node: key + value + next_pointer
        # Assume key and value are references (8 bytes each)
        sc_node_size = 8 + 8 + pointer_size  # key ref + value ref + next pointer
        sc_ht = SeparateChainingHashTable()
        for i, key in enumerate(self.test_keys):
            sc_ht.insert(key, i)
        
        sc_base_array = sc_ht.capacity * pointer_size
        sc_nodes = sc_ht.size * sc_node_size
        sc_total = sc_base_array + sc_nodes
        
        results["Separate Chaining"] = {
            "base_array_bytes": sc_base_array,
            "node_overhead_bytes": sc_nodes,
            "total_bytes": sc_total,
            "bytes_per_element": sc_total / sc_ht.size,
            "capacity": sc_ht.capacity,
            "size": sc_ht.size,
        }
        
        # Open Addressing memory:
        # - Keys array: capacity * 8 (references)
        # - Values array: capacity * 8 (references)
        # - States array: capacity * 1 (enum value)
        oa_ht = OpenAddressingHashTable(probing_strategy="linear")
        for i, key in enumerate(self.test_keys):
            oa_ht.insert(key, i)
        
        oa_keys = oa_ht.capacity * 8
        oa_values = oa_ht.capacity * 8
        oa_states = oa_ht.capacity * 1
        oa_total = oa_keys + oa_values + oa_states
        
        results["Open Addressing"] = {
            "keys_array_bytes": oa_keys,
            "values_array_bytes": oa_values,
            "states_array_bytes": oa_states,
            "total_bytes": oa_total,
            "bytes_per_element": oa_total / oa_ht.size,
            "capacity": oa_ht.capacity,
            "size": oa_ht.size,
        }
        
        return results
    
    def run_full_comparison(self) -> None:
        """Run complete comparison and print results."""
        print("="*80)
        print("COMPREHENSIVE COMPARISON: OPEN ADDRESSING vs SEPARATE CHAINING")
        print(f"Test size: {self.n_elements} elements")
        print("="*80)
        
        # 1. Insertion Performance
        print("\n" + "-"*80)
        print("1. INSERTION PERFORMANCE")
        print("-"*80)
        
        insert_results = self.benchmark_insertions()
        
        print(f"\n{'Strategy':<30} {'Time (ms)':<15} {'Ops/sec':<15} {'Collisions':<12}")
        print("-" * 72)
        
        for name, stats in insert_results.items():
            collision_rate = stats.get('collision_rate', 0) * 100
            print(f"{name:<30} {stats['time_ms']:<15.2f} {stats['ops_per_sec']:<15.0f} {collision_rate:<11.1f}%")
        
        # 2. Search Performance
        print("\n" + "-"*80)
        print("2. SEARCH PERFORMANCE")
        print("-"*80)
        
        search_results = self.benchmark_searches()
        
        print(f"\n{'Strategy':<30} {'Hit Time (ms)':<15} {'Miss Time (ms)':<15} {'Hits/sec':<12}")
        print("-" * 72)
        
        for name, stats in search_results.items():
            print(f"{name:<30} {stats['search_time_ms']:<15.2f} {stats['miss_time_ms']:<15.2f} "
                  f"{stats['searches_per_sec']:<11.0f}")
        
        # 3. Deletion Performance
        print("\n" + "-"*80)
        print("3. DELETION PERFORMANCE")
        print("-"*80)
        
        delete_results = self.benchmark_deletions()
        
        print(f"\n{'Strategy':<30} {'Time (ms)':<15} {'Deletes/sec':<15}")
        print("-" * 60)
        
        for name, stats in delete_results.items():
            print(f"{name:<30} {stats['delete_time_ms']:<15.2f} {stats['deletes_per_sec']:<14.0f}")
        
        # 4. Memory Usage
        print("\n" + "-"*80)
        print("4. MEMORY USAGE ESTIMATION")
        print("-"*80)
        
        memory_results = self.estimate_memory_usage()
        
        print(f"\n{'Strategy':<25} {'Total (KB)':<12} {'Per Element':<15} {'Capacity':<12}")
        print("-" * 64)
        
        for name, stats in memory_results.items():
            print(f"{name:<25} {stats['total_bytes']/1024:<12.2f} {stats['bytes_per_element']:<15.1f} "
                  f"{stats['capacity']:<11}")
        
        # 5. Summary & Recommendations
        self._print_recommendations()
    
    def _print_recommendations(self):
        """Print recommendations based on comparison."""
        print("\n" + "="*80)
        print("SUMMARY & RECOMMENDATIONS")
        print("="*80)
        
        print("""
┌─────────────────────────────────────────────────────────────────────────────┐
│                    WHEN TO USE SEPARATE CHAINING                            │
├─────────────────────────────────────────────────────────────────────────────┤
│ ✓ Unpredictable or variable load factors                                    │
│ ✓ Frequent deletion operations                                              │
│ ✓ When hash function quality is uncertain                                   │
│ ✓ Memory is not severely constrained                                        │
│ ✓ Simple implementation is preferred                                        │
│                                                                             │
│ REAL-WORLD EXAMPLES:                                                        │
│ • Database hash indexes (PostgreSQL)                                        │
│ • Symbol tables in compilers                                                │
│ • Network routing tables                                                    │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                      WHEN TO USE OPEN ADDRESSING                            │
├─────────────────────────────────────────────────────────────────────────────┤
│ ✓ Memory efficiency is critical                                             │
│ ✓ Cache performance matters (embedded systems, hot paths)                   │
│ ✓ Load factor can be controlled (automatic resizing)                        │
│ ✓ Workload is primarily insertions and lookups                              │
│ ✓ Keys are well-distributed and predictable                                 │
│                                                                             │
│ REAL-WORLD EXAMPLES:                                                        │
│ • Python dictionaries (open addressing with perturbation)                   │
│ • Google's Swiss Tables (SIMD-accelerated open addressing)                  │
│ • Game engines (memory-constrained, cache-sensitive)                        │
│ • Embedded systems                                                          │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                         KEY TRADE-OFFS                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│ SEPARATE CHAINING:           │  OPEN ADDRESSING:                            │
│ • O(1 + α) average ops       │  • O(1/(1-α)) average ops                   │
│ • Linear degradation         │  • Exponential degradation near full        │
│ • More memory per element    │  • Less memory overhead                      │
│ • Poor cache locality        │  • Better cache locality                     │
│ • Simple deletion            │  • Tombstone complexity                      │
│ • α can exceed 1.0           │  • α must stay below ~0.7                    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
""")


class LoadFactorComparison:
    """Compare performance at different load factors."""
    
    @staticmethod
    def compare(n_elements: int = 5000):
        """Compare both strategies across load factors."""
        print("\n" + "="*80)
        print("LOAD FACTOR COMPARISON: Separate Chaining vs Open Addressing")
        print("="*80)
        
        load_factors = [0.3, 0.5, 0.7, 0.9, 1.0, 1.5, 2.0]
        
        print(f"\nInserting {n_elements} elements at various load factors:\n")
        
        # Header
        print(f"{'Load':<8} │ {'SEPARATE CHAINING':<25} │ {'OPEN ADDRESSING (Linear)':<25}")
        print(f"{'Factor':<8} │ {'Avg Probes':>12} {'Max Chain':>11} │ {'Avg Probes':>12} {'Max Probe':>11}")
        print("-" * 75)
        
        keys = [f"key_{i}_{random.randint(0, 1000)}" for i in range(n_elements)]
        
        for lf in load_factors:
            # Separate Chaining
            sc_capacity = max(1, int(n_elements / lf))
            sc_ht = SeparateChainingHashTable(
                initial_capacity=sc_capacity,
                load_factor_threshold=100.0  # Don't resize
            )
            for i, key in enumerate(keys):
                sc_ht.insert(key, i)
            sc_stats = sc_ht.get_statistics()
            
            # Open Addressing (only valid for α < 1)
            if lf < 1.0:
                oa_capacity = max(n_elements + 1, int(n_elements / lf))
                oa_ht = OpenAddressingHashTable(
                    initial_capacity=oa_capacity,
                    probing_strategy="linear",
                    load_factor_threshold=1.0
                )
                for i, key in enumerate(keys):
                    oa_ht.insert(key, i)
                oa_stats = oa_ht.get_statistics()
                oa_avg = f"{oa_stats['avg_probes_per_insert']:.2f}"
                oa_max = f"{oa_stats['max_probe_sequence']}"
            else:
                oa_avg = "N/A"
                oa_max = "(α ≥ 1.0)"
            
            print(f"{lf:<8.1f} │ {sc_stats['avg_probes_per_insert']:>12.2f} "
                  f"{sc_stats['max_chain_length']:>11} │ {oa_avg:>12} {oa_max:>11}")
        
        print("\n→ Note: Open Addressing cannot handle load factors ≥ 1.0")
        print("→ Separate Chaining degrades gracefully even at high load factors")


if __name__ == "__main__":
    # Run comprehensive comparison
    random.seed(42)  # For reproducibility
    
    comp = ComprehensiveComparison(n_elements=10000)
    comp.run_full_comparison()
    
    # Load factor comparison
    LoadFactorComparison.compare(n_elements=5000)
