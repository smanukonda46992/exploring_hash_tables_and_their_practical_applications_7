"""
Real-World Applications of Hash Tables
Demonstrates practical use cases where hash tables solve real problems.

Applications covered:
1. Database Indexing (Separate Chaining)
2. Caching System (Open Addressing)
3. Spell Checker with Dictionary
4. Word Frequency Counter
5. Two-Sum Problem
"""

import time
import random
from typing import List, Dict, Set, Tuple, Optional, Any
from separate_chaining import SeparateChainingHashTable
from open_addressing import OpenAddressingHashTable


# ============================================================================
# APPLICATION 1: Simple Database Index
# ============================================================================

class DatabaseIndex:
    """
    Simulates a database hash index for fast record lookup.
    
    Real-world usage: PostgreSQL, MySQL hash indexes
    Uses separate chaining for flexible load handling.
    """
    
    def __init__(self):
        self.primary_index = SeparateChainingHashTable()
        self.secondary_indexes: Dict[str, SeparateChainingHashTable] = {}
    
    def create_index(self, column_name: str) -> None:
        """Create a secondary index on a column."""
        self.secondary_indexes[column_name] = SeparateChainingHashTable()
    
    def insert_record(self, record_id: int, data: dict) -> None:
        """Insert a record with primary and secondary index updates."""
        # Primary index
        self.primary_index.insert(record_id, data)
        
        # Update secondary indexes
        for col_name, index in self.secondary_indexes.items():
            if col_name in data:
                # Store list of record IDs for this value
                existing = index.get(data[col_name])
                if existing is None:
                    existing = []
                existing.append(record_id)
                index.insert(data[col_name], existing)
    
    def find_by_id(self, record_id: int) -> Optional[dict]:
        """O(1) lookup by primary key."""
        return self.primary_index.get(record_id)
    
    def find_by_column(self, column_name: str, value: Any) -> List[dict]:
        """O(1) average lookup by indexed column."""
        if column_name not in self.secondary_indexes:
            raise ValueError(f"No index on column: {column_name}")
        
        record_ids = self.secondary_indexes[column_name].get(value)
        if record_ids is None:
            return []
        
        return [self.primary_index.get(rid) for rid in record_ids]


# ============================================================================
# APPLICATION 2: LRU Cache with Open Addressing
# ============================================================================

class LRUCache:
    """
    Least Recently Used Cache implementation.
    
    Real-world usage: Web caches, database query caches, CDNs
    Uses open addressing for memory efficiency.
    """
    
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.cache = OpenAddressingHashTable(probing_strategy="double")
        self.access_order: List[Any] = []
        self.hits = 0
        self.misses = 0
    
    def get(self, key: Any) -> Optional[Any]:
        """Get item from cache."""
        value = self.cache.get(key)
        if value is not None:
            self.hits += 1
            # Move to most recently used
            if key in self.access_order:
                self.access_order.remove(key)
            self.access_order.append(key)
            return value
        else:
            self.misses += 1
            return None
    
    def put(self, key: Any, value: Any) -> None:
        """Put item in cache, evicting LRU if necessary."""
        if self.cache.contains(key):
            self.access_order.remove(key)
        elif len(self.cache) >= self.capacity:
            # Evict LRU item
            lru_key = self.access_order.pop(0)
            self.cache.delete(lru_key)
        
        self.cache.insert(key, value)
        self.access_order.append(key)
    
    def get_stats(self) -> dict:
        """Get cache statistics."""
        total = self.hits + self.misses
        return {
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": self.hits / total if total > 0 else 0,
            "size": len(self.cache),
            "capacity": self.capacity,
        }


# ============================================================================
# APPLICATION 3: Spell Checker
# ============================================================================

class SpellChecker:
    """
    Spell checker using hash table for O(1) word lookup.
    
    Real-world usage: Text editors, search engines, autocorrect
    """
    
    def __init__(self):
        self.dictionary = SeparateChainingHashTable()
        self.word_count = 0
    
    def load_dictionary(self, words: List[str]) -> None:
        """Load words into dictionary."""
        for word in words:
            self.dictionary.insert(word.lower(), True)
            self.word_count += 1
    
    def is_correct(self, word: str) -> bool:
        """Check if word is spelled correctly. O(1) average."""
        return self.dictionary.contains(word.lower())
    
    def check_text(self, text: str) -> List[str]:
        """Return list of misspelled words."""
        words = text.lower().split()
        misspelled = []
        
        for word in words:
            # Remove punctuation
            clean_word = ''.join(c for c in word if c.isalnum())
            if clean_word and not self.is_correct(clean_word):
                misspelled.append(word)
        
        return misspelled
    
    def suggest_corrections(self, word: str, max_suggestions: int = 5) -> List[str]:
        """
        Suggest corrections for misspelled word.
        Uses simple edit distance of 1.
        """
        word = word.lower()
        suggestions = []
        
        # Try single character deletions
        for i in range(len(word)):
            candidate = word[:i] + word[i+1:]
            if self.is_correct(candidate):
                suggestions.append(candidate)
        
        # Try single character substitutions
        for i in range(len(word)):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                candidate = word[:i] + c + word[i+1:]
                if self.is_correct(candidate) and candidate != word:
                    suggestions.append(candidate)
        
        # Try single character insertions
        for i in range(len(word) + 1):
            for c in 'abcdefghijklmnopqrstuvwxyz':
                candidate = word[:i] + c + word[i:]
                if self.is_correct(candidate):
                    suggestions.append(candidate)
        
        # Return unique suggestions
        return list(set(suggestions))[:max_suggestions]


# ============================================================================
# APPLICATION 4: Word Frequency Counter
# ============================================================================

class WordFrequencyCounter:
    """
    Count word frequencies in text using hash table.
    
    Real-world usage: Search engines, text analysis, NLP
    """
    
    def __init__(self):
        self.frequencies = SeparateChainingHashTable()
        self.total_words = 0
    
    def process_text(self, text: str) -> None:
        """Process text and count word frequencies."""
        words = text.lower().split()
        
        for word in words:
            clean_word = ''.join(c for c in word if c.isalnum())
            if clean_word:
                current_count = self.frequencies.get(clean_word) or 0
                self.frequencies.insert(clean_word, current_count + 1)
                self.total_words += 1
    
    def get_frequency(self, word: str) -> int:
        """Get frequency of a specific word. O(1) average."""
        return self.frequencies.get(word.lower()) or 0
    
    def get_top_words(self, n: int = 10) -> List[Tuple[str, int]]:
        """Get most frequent words (requires traversal)."""
        # Collect all word-frequency pairs
        word_counts = []
        for i in range(self.frequencies.capacity):
            current = self.frequencies.buckets[i]
            while current:
                word_counts.append((current.key, current.value))
                current = current.next
        
        # Sort by frequency
        word_counts.sort(key=lambda x: x[1], reverse=True)
        return word_counts[:n]


# ============================================================================
# APPLICATION 5: Two-Sum Problem Solver
# ============================================================================

class TwoSumSolver:
    """
    Solve the classic Two-Sum problem using hash table.
    
    Given an array of integers and a target sum, find two numbers
    that add up to the target. Hash table enables O(n) solution
    instead of O(n²) brute force.
    
    Real-world usage: Financial calculations, data matching
    """
    
    @staticmethod
    def find_pair(numbers: List[int], target: int) -> Optional[Tuple[int, int]]:
        """
        Find two numbers that sum to target.
        
        Time Complexity: O(n) with hash table vs O(n²) brute force
        Space Complexity: O(n)
        
        Args:
            numbers: List of integers
            target: Target sum
            
        Returns:
            Tuple of indices if found, None otherwise
        """
        seen = OpenAddressingHashTable(probing_strategy="double")
        
        for i, num in enumerate(numbers):
            complement = target - num
            complement_idx = seen.get(complement)
            
            if complement_idx is not None:
                return (complement_idx, i)
            
            seen.insert(num, i)
        
        return None
    
    @staticmethod
    def find_all_pairs(numbers: List[int], target: int) -> List[Tuple[int, int]]:
        """Find all pairs of indices that sum to target."""
        index_map = SeparateChainingHashTable()
        pairs = []
        
        # Store all indices for each number
        for i, num in enumerate(numbers):
            existing = index_map.get(num)
            if existing is None:
                existing = []
            existing.append(i)
            index_map.insert(num, existing)
        
        # Find pairs
        seen = set()
        for i, num in enumerate(numbers):
            complement = target - num
            complement_indices = index_map.get(complement)
            
            if complement_indices:
                for j in complement_indices:
                    if i != j:
                        pair = tuple(sorted([i, j]))
                        if pair not in seen:
                            seen.add(pair)
                            pairs.append(pair)
        
        return pairs


# ============================================================================
# APPLICATION 6: Symbol Table (Compiler/Interpreter)
# ============================================================================

class SymbolTable:
    """
    Symbol table for variable/function lookup in compilers/interpreters.
    
    Real-world usage: Compilers, interpreters, IDEs
    Supports nested scopes with scope chaining.
    """
    
    def __init__(self):
        self.scopes: List[SeparateChainingHashTable] = [SeparateChainingHashTable()]
    
    def enter_scope(self) -> None:
        """Enter a new scope."""
        self.scopes.append(SeparateChainingHashTable())
    
    def exit_scope(self) -> None:
        """Exit current scope."""
        if len(self.scopes) > 1:
            self.scopes.pop()
    
    def define(self, name: str, symbol_info: dict) -> None:
        """Define a symbol in current scope."""
        self.scopes[-1].insert(name, symbol_info)
    
    def lookup(self, name: str) -> Optional[dict]:
        """
        Look up symbol, searching from innermost to outermost scope.
        O(1) average per scope, O(d) total where d is scope depth.
        """
        for scope in reversed(self.scopes):
            result = scope.get(name)
            if result is not None:
                return result
        return None
    
    def lookup_local(self, name: str) -> Optional[dict]:
        """Look up symbol only in current scope."""
        return self.scopes[-1].get(name)


# ============================================================================
# DEMONSTRATIONS
# ============================================================================

def demo_database_index():
    """Demonstrate database index application."""
    print("\n" + "="*70)
    print("APPLICATION 1: Database Hash Index")
    print("="*70)
    
    db = DatabaseIndex()
    db.create_index("department")
    db.create_index("salary")
    
    # Insert employee records
    employees = [
        (1, {"name": "Alice", "department": "Engineering", "salary": 75000}),
        (2, {"name": "Bob", "department": "Engineering", "salary": 80000}),
        (3, {"name": "Charlie", "department": "Marketing", "salary": 65000}),
        (4, {"name": "Diana", "department": "Engineering", "salary": 90000}),
        (5, {"name": "Eve", "department": "Marketing", "salary": 70000}),
    ]
    
    for emp_id, data in employees:
        db.insert_record(emp_id, data)
    
    print("\n1. Lookup by primary key (ID=3):")
    print(f"   {db.find_by_id(3)}")
    
    print("\n2. Find all in Engineering department:")
    for emp in db.find_by_column("department", "Engineering"):
        print(f"   {emp}")


def demo_cache():
    """Demonstrate LRU cache application."""
    print("\n" + "="*70)
    print("APPLICATION 2: LRU Cache")
    print("="*70)
    
    cache = LRUCache(capacity=3)
    
    print("\nSimulating web page cache (capacity=3):")
    
    operations = [
        ("PUT", "/home", "<html>Home Page</html>"),
        ("PUT", "/about", "<html>About Page</html>"),
        ("PUT", "/contact", "<html>Contact Page</html>"),
        ("GET", "/home", None),
        ("PUT", "/products", "<html>Products Page</html>"),  # Evicts /about (LRU)
        ("GET", "/about", None),  # Miss
        ("GET", "/home", None),   # Hit
    ]
    
    for op, key, value in operations:
        if op == "PUT":
            cache.put(key, value)
            print(f"  PUT {key}")
        else:
            result = cache.get(key)
            status = "HIT" if result else "MISS"
            print(f"  GET {key} → {status}")
    
    print(f"\nCache Statistics: {cache.get_stats()}")


def demo_spell_checker():
    """Demonstrate spell checker application."""
    print("\n" + "="*70)
    print("APPLICATION 3: Spell Checker")
    print("="*70)
    
    checker = SpellChecker()
    
    # Load a small dictionary
    common_words = [
        "the", "be", "to", "of", "and", "a", "in", "that", "have", "i",
        "it", "for", "not", "on", "with", "he", "as", "you", "do", "at",
        "this", "but", "his", "by", "from", "they", "we", "say", "her", "she",
        "or", "an", "will", "my", "one", "all", "would", "there", "their",
        "what", "so", "up", "out", "if", "about", "who", "get", "which", "go",
        "hello", "world", "python", "programming", "hash", "table", "algorithm"
    ]
    
    checker.load_dictionary(common_words)
    print(f"Loaded {checker.word_count} words into dictionary")
    
    test_text = "Hello wrold! Ths is a tset of the spel checker."
    print(f"\nText: '{test_text}'")
    
    misspelled = checker.check_text(test_text)
    print(f"Misspelled words: {misspelled}")
    
    for word in misspelled[:2]:
        suggestions = checker.suggest_corrections(word)
        print(f"  Suggestions for '{word}': {suggestions}")


def demo_word_frequency():
    """Demonstrate word frequency counter."""
    print("\n" + "="*70)
    print("APPLICATION 4: Word Frequency Counter")
    print("="*70)
    
    counter = WordFrequencyCounter()
    
    sample_text = """
    Hash tables are fundamental data structures in computer science.
    They provide efficient solutions for applications requiring quick data retrieval.
    Hash tables use hash functions to map keys to array indices.
    The efficiency of hash tables depends on the hash function design.
    """
    
    counter.process_text(sample_text)
    
    print(f"\nProcessed {counter.total_words} words")
    print("\nTop 10 most frequent words:")
    for word, count in counter.get_top_words(10):
        print(f"  '{word}': {count}")
    
    print(f"\nFrequency of 'hash': {counter.get_frequency('hash')}")
    print(f"Frequency of 'tables': {counter.get_frequency('tables')}")


def demo_two_sum():
    """Demonstrate Two-Sum problem solver."""
    print("\n" + "="*70)
    print("APPLICATION 5: Two-Sum Problem (O(n) with Hash Table)")
    print("="*70)
    
    numbers = [2, 7, 11, 15, 3, 6, 8, 1]
    target = 9
    
    print(f"\nArray: {numbers}")
    print(f"Target: {target}")
    
    result = TwoSumSolver.find_pair(numbers, target)
    if result:
        i, j = result
        print(f"Found: indices {result} → {numbers[i]} + {numbers[j]} = {target}")
    
    all_pairs = TwoSumSolver.find_all_pairs(numbers, target)
    print(f"\nAll pairs that sum to {target}:")
    for i, j in all_pairs:
        print(f"  indices ({i}, {j}) → {numbers[i]} + {numbers[j]} = {target}")
    
    # Performance comparison
    print("\nPerformance Comparison (10000 elements):")
    large_array = list(range(10000))
    target = 15000
    
    # Hash table approach O(n)
    start = time.perf_counter()
    TwoSumSolver.find_pair(large_array, target)
    hash_time = time.perf_counter() - start
    
    # Brute force O(n²) - only check small portion
    start = time.perf_counter()
    for i in range(min(1000, len(large_array))):
        for j in range(i+1, min(1000, len(large_array))):
            if large_array[i] + large_array[j] == target:
                break
    brute_time = (time.perf_counter() - start) * 100  # Estimate for full array
    
    print(f"  Hash Table (O(n)):      {hash_time*1000:.3f} ms")
    print(f"  Brute Force (O(n²)):    ~{brute_time*1000:.1f} ms (estimated)")


def demo_symbol_table():
    """Demonstrate symbol table for compilers."""
    print("\n" + "="*70)
    print("APPLICATION 6: Symbol Table (Compiler/Interpreter)")
    print("="*70)
    
    symbols = SymbolTable()
    
    print("\nSimulating scope handling in a program:")
    
    # Global scope
    print("  [Global] Define: x = int")
    symbols.define("x", {"type": "int", "value": 10})
    
    # Enter function scope
    print("  [Function] Enter scope")
    symbols.enter_scope()
    print("  [Function] Define: y = string")
    symbols.define("y", {"type": "string", "value": "hello"})
    print("  [Function] Define: x = float (shadows global)")
    symbols.define("x", {"type": "float", "value": 3.14})
    
    print(f"\n  Lookup 'x' in function: {symbols.lookup('x')}")
    print(f"  Lookup 'y' in function: {symbols.lookup('y')}")
    
    # Exit function scope
    print("\n  [Function] Exit scope")
    symbols.exit_scope()
    
    print(f"\n  Lookup 'x' in global: {symbols.lookup('x')}")
    print(f"  Lookup 'y' in global: {symbols.lookup('y')}")  # None - out of scope


if __name__ == "__main__":
    print("="*70)
    print("REAL-WORLD APPLICATIONS OF HASH TABLES")
    print("="*70)
    
    demo_database_index()
    demo_cache()
    demo_spell_checker()
    demo_word_frequency()
    demo_two_sum()
    demo_symbol_table()
    
    print("\n" + "="*70)
    print("All demonstrations completed!")
    print("="*70)
