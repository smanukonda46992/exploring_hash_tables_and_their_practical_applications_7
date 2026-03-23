"""
Visualization and Results Generator for Hash Tables Assignment
Generates performance graphs and saves results to files.
"""

import random
import time
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from separate_chaining import SeparateChainingHashTable
from open_addressing import OpenAddressingHashTable
from hash_functions import HashFunctionExamples

# Check if matplotlib is available
try:
    import matplotlib
    matplotlib.use('Agg')  # Use non-interactive backend
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False
    print("Note: matplotlib not installed. Text-based visualizations will be used.")
    print("Install with: pip install matplotlib")


class ResultsGenerator:
    """Generate and save benchmark results and visualizations."""
    
    def __init__(self, output_dir="results"):
        self.output_dir = output_dir
        # Create output directory relative to project root
        self.full_output_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            output_dir
        )
        os.makedirs(self.full_output_path, exist_ok=True)
    
    def generate_all(self):
        """Generate all results and visualizations."""
        print("="*70)
        print("GENERATING RESULTS AND VISUALIZATIONS")
        print("="*70)
        
        random.seed(42)
        
        print("\n1. Generating load factor comparison...")
        load_factor_data = self._benchmark_load_factors()
        
        print("2. Generating probing strategy comparison...")
        probing_data = self._benchmark_probing_strategies()
        
        print("3. Generating hash function distribution analysis...")
        distribution_data = self._analyze_hash_distribution()
        
        print("4. Generating operation benchmarks...")
        operation_data = self._benchmark_operations()
        
        print("\n5. Saving text results...")
        self._save_text_results(load_factor_data, probing_data, distribution_data, operation_data)
        
        if MATPLOTLIB_AVAILABLE:
            print("6. Generating graphs...")
            self._generate_load_factor_graph(load_factor_data)
            self._generate_probing_comparison_graph(probing_data)
            self._generate_distribution_graph(distribution_data)
            self._generate_operation_comparison_graph(operation_data)
            print(f"\n✓ Graphs saved to '{self.full_output_path}/' directory")
        else:
            print("6. Generating ASCII visualizations...")
            self._generate_ascii_visualizations(load_factor_data, probing_data)
        
        print("\n" + "="*70)
        print("RESULTS GENERATION COMPLETE")
        print(f"Output directory: {self.full_output_path}")
        print("="*70)
    
    def _benchmark_load_factors(self):
        """Benchmark performance at different load factors."""
        n_elements = 5000
        load_factors = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
        
        results = {
            "n_elements": n_elements,
            "load_factors": load_factors,
            "separate_chaining": {"avg_probes": [], "max_chain": [], "time_ms": []},
            "open_addressing": {"avg_probes": [], "max_probe": [], "time_ms": []}
        }
        
        keys = [f"key_{i}_{random.randint(0, 10000)}" for i in range(n_elements)]
        
        for lf in load_factors:
            # Separate Chaining
            sc_capacity = max(1, int(n_elements / lf))
            sc_ht = SeparateChainingHashTable(initial_capacity=sc_capacity, load_factor_threshold=100.0)
            
            start = time.perf_counter()
            for i, key in enumerate(keys):
                sc_ht.insert(key, i)
            sc_time = time.perf_counter() - start
            
            sc_stats = sc_ht.get_statistics()
            results["separate_chaining"]["avg_probes"].append(sc_stats['avg_probes_per_insert'])
            results["separate_chaining"]["max_chain"].append(sc_stats['max_chain_length'])
            results["separate_chaining"]["time_ms"].append(sc_time * 1000)
            
            # Open Addressing
            oa_capacity = max(n_elements + 100, int(n_elements / lf))
            oa_ht = OpenAddressingHashTable(initial_capacity=oa_capacity, load_factor_threshold=1.0)
            
            start = time.perf_counter()
            for i, key in enumerate(keys):
                oa_ht.insert(key, i)
            oa_time = time.perf_counter() - start
            
            oa_stats = oa_ht.get_statistics()
            results["open_addressing"]["avg_probes"].append(oa_stats['avg_probes_per_insert'])
            results["open_addressing"]["max_probe"].append(oa_stats['max_probe_sequence'])
            results["open_addressing"]["time_ms"].append(oa_time * 1000)
        
        return results
    
    def _benchmark_probing_strategies(self):
        """Benchmark different probing strategies."""
        n_elements = 5000
        strategies = ["linear", "quadratic", "double"]
        
        results = {
            "n_elements": n_elements,
            "strategies": strategies,
            "avg_probes": [],
            "max_probes": [],
            "collision_rates": [],
            "times_ms": []
        }
        
        keys = [f"key_{i}_{random.randint(0, 10000)}" for i in range(n_elements)]
        
        for strategy in strategies:
            ht = OpenAddressingHashTable(probing_strategy=strategy)
            
            start = time.perf_counter()
            for i, key in enumerate(keys):
                ht.insert(key, i)
            elapsed = time.perf_counter() - start
            
            stats = ht.get_statistics()
            results["avg_probes"].append(stats['avg_probes_per_insert'])
            results["max_probes"].append(stats['max_probe_sequence'])
            results["collision_rates"].append(stats['collision_rate'] * 100)
            results["times_ms"].append(elapsed * 1000)
        
        return results
    
    def _analyze_hash_distribution(self):
        """Analyze hash function distribution quality."""
        table_size = 101
        n_keys = 1000
        
        hf = HashFunctionExamples(table_size)
        
        results = {
            "table_size": table_size,
            "n_keys": n_keys,
            "functions": {},
        }
        
        int_keys = list(range(n_keys))
        
        functions = [
            ("Division Method", hf.division_method),
            ("Multiplication Method", hf.multiplication_method),
            ("Universal Hashing", hf.universal_hash),
        ]
        
        for name, func in functions:
            buckets = [0] * table_size
            for key in int_keys:
                buckets[func(key)] += 1
            
            non_empty = sum(1 for b in buckets if b > 0)
            max_bucket = max(buckets)
            variance = sum((b - n_keys/table_size)**2 for b in buckets) / table_size
            
            results["functions"][name] = {
                "bucket_utilization": non_empty / table_size * 100,
                "max_bucket_size": max_bucket,
                "variance": variance,
                "distribution": buckets[:20]
            }
        
        return results
    
    def _benchmark_operations(self):
        """Benchmark insert, search, and delete operations."""
        n_elements = 10000
        
        results = {
            "n_elements": n_elements,
            "operations": ["Insert", "Search (Hit)", "Search (Miss)", "Delete"],
            "separate_chaining": [],
            "open_addressing_linear": [],
            "open_addressing_double": []
        }
        
        keys = [f"key_{i}" for i in range(n_elements)]
        search_keys = random.sample(keys, 5000)
        miss_keys = [f"miss_{i}" for i in range(5000)]
        delete_keys = random.sample(keys, 2000)
        
        # Separate Chaining
        sc_times = []
        sc_ht = SeparateChainingHashTable()
        
        start = time.perf_counter()
        for i, key in enumerate(keys):
            sc_ht.insert(key, i)
        sc_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in search_keys:
            sc_ht.get(key)
        sc_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in miss_keys:
            sc_ht.get(key)
        sc_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in delete_keys:
            sc_ht.delete(key)
        sc_times.append((time.perf_counter() - start) * 1000)
        
        results["separate_chaining"] = sc_times
        
        # Open Addressing Linear
        oa_linear_times = []
        oa_linear = OpenAddressingHashTable(probing_strategy="linear")
        
        start = time.perf_counter()
        for i, key in enumerate(keys):
            oa_linear.insert(key, i)
        oa_linear_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in search_keys:
            oa_linear.get(key)
        oa_linear_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in miss_keys:
            oa_linear.get(key)
        oa_linear_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in delete_keys:
            oa_linear.delete(key)
        oa_linear_times.append((time.perf_counter() - start) * 1000)
        
        results["open_addressing_linear"] = oa_linear_times
        
        # Open Addressing Double
        oa_double_times = []
        oa_double = OpenAddressingHashTable(probing_strategy="double")
        
        start = time.perf_counter()
        for i, key in enumerate(keys):
            oa_double.insert(key, i)
        oa_double_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in search_keys:
            oa_double.get(key)
        oa_double_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in miss_keys:
            oa_double.get(key)
        oa_double_times.append((time.perf_counter() - start) * 1000)
        
        start = time.perf_counter()
        for key in delete_keys:
            oa_double.delete(key)
        oa_double_times.append((time.perf_counter() - start) * 1000)
        
        results["open_addressing_double"] = oa_double_times
        
        return results
    
    def _save_text_results(self, load_factor_data, probing_data, distribution_data, operation_data):
        """Save results to text file."""
        filepath = os.path.join(self.full_output_path, "benchmark_results.txt")
        
        with open(filepath, 'w') as f:
            f.write("="*70 + "\n")
            f.write("HASH TABLE BENCHMARK RESULTS\n")
            f.write("Author: Sai Mohan Manukonda (smanukonda46992)\n")
            f.write("Student ID: 005046992\n")
            f.write("="*70 + "\n\n")
            
            # Load Factor Results
            f.write("1. LOAD FACTOR ANALYSIS\n")
            f.write("-"*70 + "\n")
            f.write(f"{'Load Factor':<12} {'SC Avg Probes':<15} {'OA Avg Probes':<15} {'SC Time':<12} {'OA Time':<12}\n")
            f.write("-"*70 + "\n")
            
            for i, lf in enumerate(load_factor_data["load_factors"]):
                sc_avg = load_factor_data["separate_chaining"]["avg_probes"][i]
                oa_avg = load_factor_data["open_addressing"]["avg_probes"][i]
                sc_time = load_factor_data["separate_chaining"]["time_ms"][i]
                oa_time = load_factor_data["open_addressing"]["time_ms"][i]
                f.write(f"{lf:<12.1f} {sc_avg:<15.2f} {oa_avg:<15.2f} {sc_time:<12.2f} {oa_time:<12.2f}\n")
            
            f.write("\n")
            
            # Probing Strategy Results
            f.write("2. PROBING STRATEGY COMPARISON\n")
            f.write("-"*70 + "\n")
            f.write(f"{'Strategy':<15} {'Avg Probes':<12} {'Max Probes':<12} {'Collision %':<12} {'Time (ms)':<12}\n")
            f.write("-"*70 + "\n")
            
            for i, strategy in enumerate(probing_data["strategies"]):
                f.write(f"{strategy:<15} {probing_data['avg_probes'][i]:<12.2f} "
                       f"{probing_data['max_probes'][i]:<12} {probing_data['collision_rates'][i]:<12.1f} "
                       f"{probing_data['times_ms'][i]:<12.2f}\n")
            
            f.write("\n")
            
            # Distribution Results
            f.write("3. HASH FUNCTION DISTRIBUTION\n")
            f.write("-"*70 + "\n")
            for name, data in distribution_data["functions"].items():
                f.write(f"\n{name}:\n")
                f.write(f"  Bucket Utilization: {data['bucket_utilization']:.1f}%\n")
                f.write(f"  Max Bucket Size: {data['max_bucket_size']}\n")
                f.write(f"  Variance: {data['variance']:.2f}\n")
            
            f.write("\n")
            
            # Operation Benchmarks
            f.write("4. OPERATION BENCHMARKS (ms)\n")
            f.write("-"*70 + "\n")
            f.write(f"{'Operation':<20} {'Sep. Chain':<15} {'OA Linear':<15} {'OA Double':<15}\n")
            f.write("-"*70 + "\n")
            
            for i, op in enumerate(operation_data["operations"]):
                sc = operation_data["separate_chaining"][i]
                oa_l = operation_data["open_addressing_linear"][i]
                oa_d = operation_data["open_addressing_double"][i]
                f.write(f"{op:<20} {sc:<15.2f} {oa_l:<15.2f} {oa_d:<15.2f}\n")
        
        print(f"   Results saved to: {filepath}")
    
    def _generate_load_factor_graph(self, data):
        """Generate load factor comparison graph."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        ax1 = axes[0]
        ax1.plot(data["load_factors"], data["separate_chaining"]["avg_probes"], 
                'b-o', label='Separate Chaining', linewidth=2, markersize=8)
        ax1.plot(data["load_factors"], data["open_addressing"]["avg_probes"], 
                'r-s', label='Open Addressing', linewidth=2, markersize=8)
        ax1.set_xlabel('Load Factor (α)', fontsize=12)
        ax1.set_ylabel('Average Probes per Insert', fontsize=12)
        ax1.set_title('Average Probes vs Load Factor', fontsize=14, fontweight='bold')
        ax1.legend(fontsize=10)
        ax1.grid(True, alpha=0.3)
        ax1.set_xlim(0, 1)
        
        ax2 = axes[1]
        ax2.plot(data["load_factors"], data["separate_chaining"]["time_ms"], 
                'b-o', label='Separate Chaining', linewidth=2, markersize=8)
        ax2.plot(data["load_factors"], data["open_addressing"]["time_ms"], 
                'r-s', label='Open Addressing', linewidth=2, markersize=8)
        ax2.set_xlabel('Load Factor (α)', fontsize=12)
        ax2.set_ylabel('Time (ms)', fontsize=12)
        ax2.set_title('Insert Time vs Load Factor', fontsize=14, fontweight='bold')
        ax2.legend(fontsize=10)
        ax2.grid(True, alpha=0.3)
        ax2.set_xlim(0, 1)
        
        plt.tight_layout()
        filepath = os.path.join(self.full_output_path, "load_factor_comparison.png")
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"   Saved: {filepath}")
    
    def _generate_probing_comparison_graph(self, data):
        """Generate probing strategy comparison graph."""
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        
        x = range(len(data["strategies"]))
        width = 0.35
        
        ax1 = axes[0]
        bars1 = ax1.bar([i - width/2 for i in x], data["avg_probes"], width, 
                       label='Avg Probes', color='steelblue')
        bars2 = ax1.bar([i + width/2 for i in x], [p/10 for p in data["max_probes"]], width, 
                       label='Max Probes (÷10)', color='coral')
        ax1.set_xlabel('Probing Strategy', fontsize=12)
        ax1.set_ylabel('Probes', fontsize=12)
        ax1.set_title('Probing Strategies: Probe Count', fontsize=14, fontweight='bold')
        ax1.set_xticks(x)
        ax1.set_xticklabels([s.capitalize() for s in data["strategies"]])
        ax1.legend()
        ax1.grid(True, alpha=0.3, axis='y')
        
        for bar in bars1:
            height = bar.get_height()
            ax1.annotate(f'{height:.2f}', xy=(bar.get_x() + bar.get_width()/2, height),
                        xytext=(0, 3), textcoords="offset points", ha='center', fontsize=9)
        
        ax2 = axes[1]
        colors = ['steelblue', 'coral', 'seagreen']
        bars = ax2.bar(data["strategies"], data["times_ms"], color=colors)
        ax2.set_xlabel('Probing Strategy', fontsize=12)
        ax2.set_ylabel('Time (ms)', fontsize=12)
        ax2.set_title('Probing Strategies: Insert Time', fontsize=14, fontweight='bold')
        ax2.set_xticklabels([s.capitalize() for s in data["strategies"]])
        ax2.grid(True, alpha=0.3, axis='y')
        
        for bar in bars:
            height = bar.get_height()
            ax2.annotate(f'{height:.1f}', xy=(bar.get_x() + bar.get_width()/2, height),
                        xytext=(0, 3), textcoords="offset points", ha='center', fontsize=10)
        
        plt.tight_layout()
        filepath = os.path.join(self.full_output_path, "probing_comparison.png")
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"   Saved: {filepath}")
    
    def _generate_distribution_graph(self, data):
        """Generate hash function distribution graph."""
        fig, axes = plt.subplots(1, 3, figsize=(15, 4))
        
        colors = ['steelblue', 'coral', 'seagreen']
        
        for idx, (name, func_data) in enumerate(data["functions"].items()):
            ax = axes[idx]
            buckets = func_data["distribution"]
            ax.bar(range(len(buckets)), buckets, color=colors[idx], alpha=0.7)
            ax.set_xlabel('Bucket Index', fontsize=10)
            ax.set_ylabel('Count', fontsize=10)
            ax.set_title(f'{name}\nVariance: {func_data["variance"]:.2f}', fontsize=11, fontweight='bold')
            ax.grid(True, alpha=0.3, axis='y')
        
        plt.suptitle('Hash Function Distribution (First 20 Buckets)', fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        filepath = os.path.join(self.full_output_path, "hash_distribution.png")
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"   Saved: {filepath}")
    
    def _generate_operation_comparison_graph(self, data):
        """Generate operation comparison graph."""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        x = range(len(data["operations"]))
        width = 0.25
        
        ax.bar([i - width for i in x], data["separate_chaining"], width, 
               label='Separate Chaining', color='steelblue')
        ax.bar(x, data["open_addressing_linear"], width, 
               label='Open Addressing (Linear)', color='coral')
        ax.bar([i + width for i in x], data["open_addressing_double"], width, 
               label='Open Addressing (Double)', color='seagreen')
        
        ax.set_xlabel('Operation', fontsize=12)
        ax.set_ylabel('Time (ms)', fontsize=12)
        ax.set_title('Hash Table Operations Performance Comparison', fontsize=14, fontweight='bold')
        ax.set_xticks(x)
        ax.set_xticklabels(data["operations"])
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        filepath = os.path.join(self.full_output_path, "operation_comparison.png")
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"   Saved: {filepath}")
    
    def _generate_ascii_visualizations(self, load_factor_data, probing_data):
        """Generate ASCII visualizations when matplotlib is not available."""
        filepath = os.path.join(self.full_output_path, "ascii_graphs.txt")
        
        with open(filepath, 'w') as f:
            f.write("="*70 + "\n")
            f.write("ASCII VISUALIZATIONS\n")
            f.write("="*70 + "\n\n")
            
            f.write("LOAD FACTOR vs AVERAGE PROBES\n")
            f.write("-"*50 + "\n")
            f.write("SC = Separate Chaining, OA = Open Addressing\n\n")
            
            max_val = max(max(load_factor_data["separate_chaining"]["avg_probes"]),
                         max(load_factor_data["open_addressing"]["avg_probes"]))
            
            for i, lf in enumerate(load_factor_data["load_factors"]):
                sc_val = load_factor_data["separate_chaining"]["avg_probes"][i]
                oa_val = load_factor_data["open_addressing"]["avg_probes"][i]
                
                sc_bar = int(sc_val / max_val * 30)
                oa_bar = int(oa_val / max_val * 30)
                
                f.write(f"a={lf:.1f} SC: {'#' * sc_bar} {sc_val:.2f}\n")
                f.write(f"     OA: {'=' * oa_bar} {oa_val:.2f}\n\n")
            
            f.write("\n")
            
            f.write("PROBING STRATEGY COMPARISON\n")
            f.write("-"*50 + "\n\n")
            
            max_probe = max(probing_data["avg_probes"])
            
            for i, strategy in enumerate(probing_data["strategies"]):
                bar_len = int(probing_data["avg_probes"][i] / max_probe * 30)
                f.write(f"{strategy:12}: {'#' * bar_len} {probing_data['avg_probes'][i]:.2f} avg probes\n")
        
        print(f"   ASCII graphs saved to: {filepath}")


if __name__ == "__main__":
    generator = ResultsGenerator(output_dir="results")
    generator.generate_all()
