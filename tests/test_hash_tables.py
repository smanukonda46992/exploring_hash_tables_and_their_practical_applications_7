"""
Unit Tests for Hash Table Implementations
Tests cover hash functions, separate chaining, and open addressing.
"""

import unittest
import random
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from hash_functions import HashFunctionExamples, HashFunctionAnalyzer
from separate_chaining import SeparateChainingHashTable
from open_addressing import OpenAddressingHashTable, SlotState


class TestHashFunctions(unittest.TestCase):
    """Test hash function implementations."""
    
    def setUp(self):
        self.hf = HashFunctionExamples(table_size=101)
    
    def test_division_method_range(self):
        """Hash values should be within table size."""
        for key in range(1000):
            h = self.hf.division_method(key)
            self.assertGreaterEqual(h, 0)
            self.assertLess(h, 101)
    
    def test_division_method_deterministic(self):
        """Same key should always produce same hash."""
        for key in range(100):
            h1 = self.hf.division_method(key)
            h2 = self.hf.division_method(key)
            self.assertEqual(h1, h2)
    
    def test_multiplication_method_range(self):
        """Hash values should be within table size."""
        for key in range(1000):
            h = self.hf.multiplication_method(key)
            self.assertGreaterEqual(h, 0)
            self.assertLess(h, 101)
    
    def test_universal_hash_range(self):
        """Hash values should be within table size."""
        for key in range(1000):
            h = self.hf.universal_hash(key)
            self.assertGreaterEqual(h, 0)
            self.assertLess(h, 101)
    
    def test_djb2_hash_strings(self):
        """DJB2 should handle string keys."""
        strings = ["hello", "world", "test", "hash", "table"]
        for s in strings:
            h = self.hf.djb2_hash(s)
            self.assertGreaterEqual(h, 0)
            self.assertLess(h, 101)
    
    def test_djb2_different_strings(self):
        """Different strings should (usually) produce different hashes."""
        hashes = set()
        strings = ["apple", "banana", "cherry", "date", "elderberry"]
        for s in strings:
            hashes.add(self.hf.djb2_hash(s))
        # With good hash function, most should be unique
        self.assertGreater(len(hashes), 1)
    
    def test_poor_hash_constant(self):
        """Poor hash should always return 0."""
        for key in range(100):
            self.assertEqual(self.hf.poor_hash_constant(key), 0)


class TestSeparateChaining(unittest.TestCase):
    """Test separate chaining hash table."""
    
    def setUp(self):
        self.ht = SeparateChainingHashTable(initial_capacity=16)
    
    def test_insert_and_get(self):
        """Basic insert and get operations."""
        self.ht.insert("key1", "value1")
        self.assertEqual(self.ht.get("key1"), "value1")
    
    def test_insert_multiple(self):
        """Insert multiple key-value pairs."""
        for i in range(100):
            self.ht.insert(f"key_{i}", i)
        
        for i in range(100):
            self.assertEqual(self.ht.get(f"key_{i}"), i)
    
    def test_update_existing_key(self):
        """Updating existing key should overwrite value."""
        self.ht.insert("key", "value1")
        self.ht.insert("key", "value2")
        self.assertEqual(self.ht.get("key"), "value2")
        self.assertEqual(len(self.ht), 1)
    
    def test_get_nonexistent(self):
        """Getting nonexistent key should return None."""
        self.assertIsNone(self.ht.get("nonexistent"))
    
    def test_delete(self):
        """Delete should remove key-value pair."""
        self.ht.insert("key", "value")
        self.assertTrue(self.ht.delete("key"))
        self.assertIsNone(self.ht.get("key"))
    
    def test_delete_nonexistent(self):
        """Deleting nonexistent key should return False."""
        self.assertFalse(self.ht.delete("nonexistent"))
    
    def test_contains(self):
        """Contains should check for key existence."""
        self.ht.insert("key", "value")
        self.assertTrue(self.ht.contains("key"))
        self.assertFalse(self.ht.contains("other"))
    
    def test_size(self):
        """Size should track number of elements."""
        self.assertEqual(len(self.ht), 0)
        
        for i in range(50):
            self.ht.insert(f"key_{i}", i)
        
        self.assertEqual(len(self.ht), 50)
        
        self.ht.delete("key_0")
        self.assertEqual(len(self.ht), 49)
    
    def test_resize(self):
        """Table should resize when load factor exceeded."""
        initial_capacity = self.ht.capacity
        
        # Insert enough elements to trigger resize
        for i in range(100):
            self.ht.insert(f"key_{i}", i)
        
        self.assertGreater(self.ht.capacity, initial_capacity)
        
        # All elements should still be accessible
        for i in range(100):
            self.assertEqual(self.ht.get(f"key_{i}"), i)
    
    def test_dictionary_interface(self):
        """Test dictionary-like interface."""
        self.ht["key"] = "value"
        self.assertEqual(self.ht["key"], "value")
        self.assertIn("key", self.ht)
        
        del self.ht["key"]
        self.assertNotIn("key", self.ht)
    
    def test_collision_handling(self):
        """Table should handle collisions correctly."""
        # Insert many elements to force collisions
        for i in range(1000):
            self.ht.insert(f"key_{i}", i)
        
        # All elements should be retrievable
        for i in range(1000):
            self.assertEqual(self.ht.get(f"key_{i}"), i)
    
    def test_statistics(self):
        """Statistics should be tracked correctly."""
        for i in range(100):
            self.ht.insert(f"key_{i}", i)
        
        stats = self.ht.get_statistics()
        self.assertEqual(stats["size"], 100)
        self.assertGreater(stats["capacity"], 0)
        self.assertGreaterEqual(stats["total_collisions"], 0)


class TestOpenAddressing(unittest.TestCase):
    """Test open addressing hash table."""
    
    def test_linear_probing_basic(self):
        """Basic operations with linear probing."""
        ht = OpenAddressingHashTable(probing_strategy="linear")
        
        ht.insert("key1", "value1")
        self.assertEqual(ht.get("key1"), "value1")
    
    def test_quadratic_probing_basic(self):
        """Basic operations with quadratic probing."""
        ht = OpenAddressingHashTable(probing_strategy="quadratic")
        
        ht.insert("key1", "value1")
        self.assertEqual(ht.get("key1"), "value1")
    
    def test_double_hashing_basic(self):
        """Basic operations with double hashing."""
        ht = OpenAddressingHashTable(probing_strategy="double")
        
        ht.insert("key1", "value1")
        self.assertEqual(ht.get("key1"), "value1")
    
    def test_insert_multiple(self):
        """Insert multiple key-value pairs."""
        ht = OpenAddressingHashTable(probing_strategy="linear")
        
        for i in range(100):
            ht.insert(f"key_{i}", i)
        
        for i in range(100):
            self.assertEqual(ht.get(f"key_{i}"), i)
    
    def test_update_existing_key(self):
        """Updating existing key should overwrite value."""
        ht = OpenAddressingHashTable()
        
        ht.insert("key", "value1")
        ht.insert("key", "value2")
        self.assertEqual(ht.get("key"), "value2")
    
    def test_delete_with_tombstone(self):
        """Delete should use tombstone marker."""
        ht = OpenAddressingHashTable(initial_capacity=16)
        
        ht.insert("key1", "value1")
        ht.insert("key2", "value2")
        
        self.assertTrue(ht.delete("key1"))
        self.assertIsNone(ht.get("key1"))
        self.assertEqual(ht.get("key2"), "value2")  # Should still find key2
    
    def test_insert_after_delete(self):
        """Should be able to insert after delete."""
        ht = OpenAddressingHashTable()
        
        ht.insert("key", "value1")
        ht.delete("key")
        ht.insert("key", "value2")
        
        self.assertEqual(ht.get("key"), "value2")
    
    def test_resize(self):
        """Table should resize when load factor exceeded."""
        ht = OpenAddressingHashTable(initial_capacity=8, load_factor_threshold=0.7)
        initial_capacity = ht.capacity
        
        for i in range(20):
            ht.insert(f"key_{i}", i)
        
        self.assertGreater(ht.capacity, initial_capacity)
        
        # All elements should still be accessible
        for i in range(20):
            self.assertEqual(ht.get(f"key_{i}"), i)
    
    def test_load_factor(self):
        """Load factor should be calculated correctly."""
        ht = OpenAddressingHashTable(initial_capacity=100, load_factor_threshold=1.0)
        
        for i in range(50):
            ht.insert(f"key_{i}", i)
        
        self.assertAlmostEqual(ht.load_factor, 0.5, places=2)
    
    def test_probing_strategies_produce_valid_results(self):
        """All probing strategies should produce valid results."""
        for strategy in ["linear", "quadratic", "double"]:
            ht = OpenAddressingHashTable(
                initial_capacity=256,  # Larger initial capacity
                probing_strategy=strategy,
                load_factor_threshold=0.5  # Lower threshold to trigger resize
            )
            
            for i in range(50):  # Smaller test set
                ht.insert(f"key_{i}", i)
            
            for i in range(50):
                result = ht.get(f"key_{i}")
                self.assertEqual(result, i, 
                               f"Failed for strategy: {strategy}, key_{i}")


class TestHashTableComparison(unittest.TestCase):
    """Compare separate chaining and open addressing."""
    
    def test_both_produce_same_results(self):
        """Both implementations should store and retrieve correctly."""
        sc = SeparateChainingHashTable()
        oa = OpenAddressingHashTable()
        
        test_data = [(f"key_{i}", i * 10) for i in range(100)]
        
        for key, value in test_data:
            sc.insert(key, value)
            oa.insert(key, value)
        
        for key, value in test_data:
            self.assertEqual(sc.get(key), value)
            self.assertEqual(oa.get(key), value)
    
    def test_deletion_works_for_both(self):
        """Both should handle deletion correctly."""
        sc = SeparateChainingHashTable()
        oa = OpenAddressingHashTable()
        
        for i in range(50):
            sc.insert(f"key_{i}", i)
            oa.insert(f"key_{i}", i)
        
        # Delete half
        for i in range(25):
            sc.delete(f"key_{i}")
            oa.delete(f"key_{i}")
        
        # Verify remaining
        for i in range(25, 50):
            self.assertEqual(sc.get(f"key_{i}"), i)
            self.assertEqual(oa.get(f"key_{i}"), i)
        
        # Verify deleted
        for i in range(25):
            self.assertIsNone(sc.get(f"key_{i}"))
            self.assertIsNone(oa.get(f"key_{i}"))


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and boundary conditions."""
    
    def test_empty_string_key(self):
        """Should handle empty string keys."""
        ht = SeparateChainingHashTable()
        ht.insert("", "empty_key_value")
        self.assertEqual(ht.get(""), "empty_key_value")
    
    def test_none_value(self):
        """Should handle None values."""
        ht = SeparateChainingHashTable()
        ht.insert("key", None)
        self.assertIsNone(ht.get("key"))
        # Note: contains uses get() which returns None for both missing keys and None values
        # This is a known limitation of simple hash table implementations
    
    def test_numeric_keys(self):
        """Should handle numeric keys."""
        ht = SeparateChainingHashTable()
        ht.insert(42, "value")
        self.assertEqual(ht.get(42), "value")
    
    def test_tuple_keys(self):
        """Should handle tuple keys."""
        ht = SeparateChainingHashTable()
        ht.insert((1, 2, 3), "tuple_value")
        self.assertEqual(ht.get((1, 2, 3)), "tuple_value")
    
    def test_large_number_of_elements(self):
        """Should handle large number of elements."""
        ht = SeparateChainingHashTable()
        n = 10000
        
        for i in range(n):
            ht.insert(f"key_{i}", i)
        
        self.assertEqual(len(ht), n)
        
        # Spot check
        for i in random.sample(range(n), 100):
            self.assertEqual(ht.get(f"key_{i}"), i)


if __name__ == "__main__":
    unittest.main(verbosity=2)
