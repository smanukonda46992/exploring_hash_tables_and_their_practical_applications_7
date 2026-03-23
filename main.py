#!/usr/bin/env python3
"""
Main runner script for Hash Tables Assignment 7
Runs all demonstrations and generates output report.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def run_all_demos():
    """Run all demonstration modules."""
    print("=" * 80)
    print("ASSIGNMENT 7: EXPLORING HASH TABLES AND THEIR PRACTICAL APPLICATIONS")
    print("=" * 80)
    
    # Part 1: Hash Functions
    print("\n\n" + "=" * 80)
    print("PART 1: HASH FUNCTIONS AND THEIR IMPACT")
    print("=" * 80)
    
    from hash_functions import (
        HashFunctionExamples, 
        HashFunctionAnalyzer,
        demonstrate_avalanche_effect
    )
    
    hf = HashFunctionExamples(101)
    analyzer = HashFunctionAnalyzer(101)
    
    print("\n1.1 GOOD HASH FUNCTIONS:")
    print("-" * 40)
    
    print("\nDivision Method h(k) = k mod m:")
    for key in [42, 143, 244, 1000]:
        print(f"  h({key}) = {hf.division_method(key)}")
    
    print("\nMultiplication Method (Golden Ratio):")
    for key in [42, 143, 244, 1000]:
        print(f"  h({key}) = {hf.multiplication_method(key)}")
    
    print("\nDJB2 String Hash:")
    for key in ["apple", "banana", "cherry"]:
        print(f"  h('{key}') = {hf.djb2_hash(key)}")
    
    print("\n1.2 POOR HASH FUNCTION EXAMPLES:")
    print("-" * 40)
    
    print("\nConstant Hash (always returns 0):")
    print("  ALL keys collide -> O(n) performance!")
    
    print("\nFirst Character Only Hash:")
    for word in ["apple", "ant", "algorithm"]:
        print(f"  h('{word}') = {hf.poor_hash_first_char(word)}")
    print("  -> All words starting with 'a' collide!")
    
    # Clustering demonstration
    analyzer.demonstrate_clustering()
    
    # Avalanche effect
    demonstrate_avalanche_effect()
    
    # Part 2: Separate Chaining
    print("\n\n" + "=" * 80)
    print("PART 2: SEPARATE CHAINING HASH TABLE")
    print("=" * 80)
    
    from separate_chaining import SeparateChainingHashTable, PerformanceAnalyzer
    
    sc_ht = SeparateChainingHashTable(initial_capacity=8)
    
    items = [
        ("apple", 1.50), ("banana", 0.75), ("cherry", 2.00),
        ("date", 3.50), ("elderberry", 4.00), ("fig", 2.25)
    ]
    
    print("\nInserting items with collision handling:")
    for key, value in items:
        sc_ht.insert(key, value)
    
    sc_ht.visualize()
    
    print("\nStatistics:")
    stats = sc_ht.get_statistics()
    print(f"  Load Factor: {stats['load_factor']:.2f}")
    print(f"  Collision Rate: {stats['collision_rate']*100:.1f}%")
    print(f"  Max Chain Length: {stats['max_chain_length']}")
    
    # Load factor analysis
    PerformanceAnalyzer.analyze_load_factors()
    
    # Part 3: Open Addressing
    print("\n\n" + "=" * 80)
    print("PART 3: OPEN ADDRESSING HASH TABLE")
    print("=" * 80)
    
    from open_addressing import (
        OpenAddressingHashTable,
        ProbingStrategyComparison,
        LoadFactorAnalysis
    )
    
    print("\n3.1 PROBING STRATEGIES:")
    print("-" * 40)
    
    for strategy in ["linear", "quadratic", "double"]:
        ht = OpenAddressingHashTable(initial_capacity=11, probing_strategy=strategy)
        for key, value in items:
            ht.insert(key, value)
        stats = ht.get_statistics()
        print(f"\n{strategy.upper()} PROBING:")
        print(f"  Avg probes per insert: {stats['avg_probes_per_insert']:.2f}")
        print(f"  Max probe sequence: {stats['max_probe_sequence']}")
    
    print("\n3.2 TOMBSTONE DEMONSTRATION:")
    print("-" * 40)
    
    ht = OpenAddressingHashTable(initial_capacity=11)
    ht.insert("A", 1)
    ht.insert("B", 2)
    ht.insert("C", 3)
    print("After inserting A, B, C:")
    ht.visualize(max_slots=11)
    
    ht.delete("B")
    print("\nAfter deleting B (creates tombstone):")
    ht.visualize(max_slots=11)
    
    print(f"\nLookup 'C' (must skip tombstone): {ht.get('C')}")
    
    # Probing comparison
    ProbingStrategyComparison.compare_strategies(n_elements=3000, load_factor=0.7)
    
    # Load factor analysis
    LoadFactorAnalysis.analyze()
    
    # Part 4: Comparison
    print("\n\n" + "=" * 80)
    print("PART 4: COMPREHENSIVE COMPARISON")
    print("=" * 80)
    
    from comparison import ComprehensiveComparison, LoadFactorComparison
    
    comp = ComprehensiveComparison(n_elements=5000)
    comp.run_full_comparison()
    
    LoadFactorComparison.compare(n_elements=3000)
    
    # Part 5: Real-World Applications
    print("\n\n" + "=" * 80)
    print("PART 5: REAL-WORLD APPLICATIONS")
    print("=" * 80)
    
    from real_world_applications import (
        demo_database_index,
        demo_cache,
        demo_spell_checker,
        demo_two_sum
    )
    
    demo_database_index()
    demo_cache()
    demo_spell_checker()
    demo_two_sum()
    
    print("\n\n" + "=" * 80)
    print("ASSIGNMENT COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    run_all_demos()
