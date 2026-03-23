# Exploring Hash Tables and Their Practical Applications

## Assignment 7 - Algorithms and Data Structures

**Author:** Sai Mohan Manukonda  
**Username:** smanukonda46992  
**UC Student ID:** 005046992  
**Course:** Algorithms and Data Structures  
**Date:** March 2026

---

A comprehensive implementation demonstrating hash tables, hash functions, collision resolution strategies (open addressing vs separate chaining), and real-world applications.

## Project Structure

```
exploring_hash_tables_and_their_practical_applications_7/
├── README.md                      # This file
├── main.py                        # Main runner script
├── Assignment7_Hash_Tables.md     # Written assignment
├── .gitignore                     # Git ignore file
├── src/
│   ├── hash_functions.py          # Hash function implementations & analysis
│   ├── separate_chaining.py       # Hash table with separate chaining
│   ├── open_addressing.py         # Hash table with open addressing
│   ├── comparison.py              # Performance comparison
│   ├── visualizations.py          # Graph generation & results
│   └── real_world_applications.py # Practical applications
├── tests/
│   └── test_hash_tables.py        # Unit tests (36 tests)
└── results/                       # Generated benchmark results & graphs
    ├── benchmark_results.txt      # Text-based results
    ├── load_factor_comparison.png # Load factor analysis graph
    ├── probing_comparison.png     # Probing strategy comparison
    ├── hash_distribution.png      # Hash function distribution
    └── operation_comparison.png   # Operations benchmark graph
```

## Installation & Running

```bash
# Navigate to the project directory
cd exploring_hash_tables_and_their_practical_applications_7

# Install matplotlib for visualizations (optional)
pip install matplotlib

# Run all demonstrations
python3 main.py

# Run individual modules
python3 src/hash_functions.py
python3 src/separate_chaining.py
python3 src/open_addressing.py
python3 src/comparison.py
python3 src/real_world_applications.py

# Generate graphs and results
python3 src/visualizations.py

# Run tests
python3 -m unittest tests.test_hash_tables -v
```

## Components

### 1. Hash Functions (`src/hash_functions.py`)

Demonstrates various hash function designs:

- **Good Hash Functions:**
  - Division Method: `h(k) = k mod m`
  - Multiplication Method: `h(k) = floor(m * (k*A mod 1))`
  - Universal Hashing: `h(k) = ((a*k + b) mod p) mod m`
  - DJB2 Hash (strings)
  - FNV-1a Hash (strings)

- **Poor Hash Functions (for demonstration):**
  - Constant hash (always returns 0)
  - First character only
  - Power-of-2 table with sequential keys

- **Analysis Tools:**
  - Distribution analysis
  - Clustering demonstration
  - Avalanche effect visualization

### 2. Separate Chaining (`src/separate_chaining.py`)

Hash table implementation using linked list chaining:

```python
from separate_chaining import SeparateChainingHashTable

ht = SeparateChainingHashTable()
ht.insert("key", "value")
value = ht.get("key")
ht.delete("key")
```

**Features:**
- Dynamic resizing
- Load factor tracking
- Performance statistics
- Visual representation

### 3. Open Addressing (`src/open_addressing.py`)

Hash table with three probing strategies:

```python
from open_addressing import OpenAddressingHashTable

# Linear probing
ht_linear = OpenAddressingHashTable(probing_strategy="linear")

# Quadratic probing
ht_quad = OpenAddressingHashTable(probing_strategy="quadratic")

# Double hashing
ht_double = OpenAddressingHashTable(probing_strategy="double")
```

**Features:**
- Three probing strategies
- Tombstone handling for deletions
- Clustering analysis
- Performance benchmarking

### 4. Comprehensive Comparison (`src/comparison.py`)

Side-by-side comparison of both strategies:

- Insertion performance
- Search performance (hits and misses)
- Deletion performance
- Memory usage estimation
- Load factor analysis

### 5. Real-World Applications (`src/real_world_applications.py`)

Practical examples demonstrating hash table usage:

1. **Database Index** - Fast record lookup with primary and secondary indexes
2. **LRU Cache** - Memory-efficient caching system
3. **Spell Checker** - O(1) dictionary lookup with suggestions
4. **Word Frequency Counter** - Text analysis
5. **Two-Sum Solver** - O(n) solution using hash tables
6. **Symbol Table** - Compiler/interpreter variable lookup

## Key Concepts Demonstrated

### Hash Function Characteristics

| Property | Description | Impact |
|----------|-------------|--------|
| Deterministic | Same input → same output | Correct retrieval |
| Uniform Distribution | Keys spread evenly | Fewer collisions |
| Avalanche Effect | Small input change → large output change | Better distribution |
| Computational Efficiency | Fast to compute | O(1) operations |

### Collision Resolution Comparison

| Aspect | Separate Chaining | Open Addressing |
|--------|-------------------|-----------------|
| Time Complexity | O(1 + α) | O(1/(1-α)) |
| Load Factor Limit | Can exceed 1.0 | Must stay < 1.0 |
| Memory | Pointer overhead | More compact |
| Cache Performance | Poor (scattered) | Good (contiguous) |
| Deletion | Simple | Requires tombstones |
| Clustering | None | Linear/Secondary |

### When to Use Each Strategy

**Use Separate Chaining when:**
- Unpredictable load factors
- Frequent deletions
- Memory not constrained
- Simple implementation needed

**Use Open Addressing when:**
- Memory efficiency critical
- Cache performance matters
- Controlled load factors
- Primarily inserts/lookups

## Performance Analysis Results

### Load Factor Impact (10,000 elements)

| Load Factor | Separate Chaining (avg probes) | Open Addressing (avg probes) |
|-------------|-------------------------------|------------------------------|
| 0.5 | 1.25 | 1.50 |
| 0.7 | 1.35 | 2.17 |
| 0.9 | 1.45 | 5.50 |
| 1.0+ | 1.50+ | N/A (full) |

### Probing Strategy Comparison

| Strategy | Clustering | Avg Probes | Max Probes |
|----------|------------|------------|------------|
| Linear | Primary clustering | Highest | Highest |
| Quadratic | Secondary clustering | Medium | Medium |
| Double Hashing | Minimal | Lowest | Lowest |

## References

- Cormen, T. H., et al. (2009). *Introduction to Algorithms* (3rd ed.)
- Knuth, D. E. (1998). *The Art of Computer Programming, Vol. 3*
- Python Software Foundation. (2023). *Dictionary Implementation*
- PostgreSQL Documentation. (2023). *Hash Indexes*

---

## Sample Results

### Load Factor Comparison Graph
![Load Factor Comparison](results/load_factor_comparison.png)

### Probing Strategy Comparison
![Probing Comparison](results/probing_comparison.png)

### Hash Function Distribution
![Hash Distribution](results/hash_distribution.png)

### Operation Performance
![Operation Comparison](results/operation_comparison.png)

*Note: Run `python3 src/visualizations.py` to generate these graphs.*

---

## License

This project is submitted as coursework for the University of the Cumberlands.

## Author

**Name:** Sai Mohan Manukonda  
**Username:** smanukonda46992  
**UC Student ID:** 005046992  
**Course:** Algorithms and Data Structures  
**Assignment:** 7 - Exploring Hash Tables and Their Practical Applications
