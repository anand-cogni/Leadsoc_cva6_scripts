#!/usr/bin/env python3
"""
Spike Simulation Script
Runs RISC-V programs using the Spike ISA simulator
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path
import time

class SpikeSimulator:
    def __init__(self, spike_path=None, readelf_path=None):
        # Try to find spike in PATH or common locations
        if spike_path:
            self.spike = spike_path
        else:
            self.spike = self.find_spike()
        
        # Find readelf tool
        self.readelf = readelf_path or self.find_readelf()
    
    def find_spike(self):
        """Find spike executable in common locations"""
        # Common locations to check
        locations = [
            "/home/ls/cva6/tools/spike/bin/spike",  # CVA6 tools directory
            "spike",  # In PATH
            "/usr/bin/spike",
            "/usr/local/bin/spike",
            "/opt/riscv/bin/spike",
            os.path.expanduser("~/riscv-tools/bin/spike"),
            os.path.expanduser("~/.local/bin/spike"),
        ]
        
        # Also check PATH explicitly
        path_env = os.environ.get('PATH', '').split(os.pathsep)
        for path_dir in path_env:
            spike_in_path = os.path.join(path_dir, 'spike')
            if spike_in_path not in locations:
                locations.append(spike_in_path)
        
        for loc in locations:
            if self.test_spike_binary(loc):
                return loc
        
        return "spike"  # Fall back to assuming it's in PATH
    
    def test_spike_binary(self, spike_path):
        """Test if a spike binary works"""
        try:
            result = subprocess.run([spike_path, "--help"], 
                                    stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT,
                                    text=True, timeout=5)
            return "Spike RISC-V ISA Simulator" in result.stdout
        except:
            return False
    
    def find_readelf(self):
        """Find readelf executable"""
        candidates = [
            "riscv-none-elf-readelf",
            "riscv32-unknown-elf-readelf",
            "riscv64-unknown-elf-readelf",
            "readelf"
        ]
        
        for candidate in candidates:
            try:
                result = subprocess.run([candidate, "--version"],
                                      stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE,
                                      timeout=5)
                if result.returncode == 0:
                    return candidate
            except:
                continue
        
        return "riscv-none-elf-readelf"  # Default fallback
    
    def detect_elf_memory_layout(self, elf_file):
        """Auto-detect memory layout from ELF file"""
        try:
            # Run readelf to get section headers
            result = subprocess.run(
                [self.readelf, "-S", elf_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=5
            )
            
            if result.returncode != 0:
                return None, None
            
            # Parse output to find .text section address
            text_addr = None
            
            for line in result.stdout.split('\n'):
                # Look specifically for .text section (executable code)
                if '.text' in line and 'PROGBITS' in line:
                    parts = line.split()
                    # Find the address column (after Type column)
                    try:
                        for i, part in enumerate(parts):
                            if part == 'PROGBITS':
                                # Address is right after PROGBITS
                                if i + 1 < len(parts):
                                    addr_str = parts[i + 1]
                                    text_addr = int(addr_str, 16)
                                    break
                    except (ValueError, IndexError):
                        continue
                    
                    if text_addr is not None:
                        break
            
            if text_addr is not None:
                # Determine base and size based on detected address
                if text_addr >= 0x80000000:
                    # Spike-style layout (DRAM at 0x80000000)
                    mem_base = "0x80000000"
                    mem_size = "0x10000000"  # 256MB
                else:
                    # CVA6-style layout (RAM at 0x0 or low addresses)
                    mem_base = "0x0"
                    mem_size = "0x1B000000"  # Cover debugger region at 0x1A110800
                
                return mem_base, mem_size
            
        except Exception as e:
            print(f"Warning: Could not auto-detect memory layout: {e}")
        
        return None, None
        
    def check_spike(self):
        """Check if Spike is available"""
        try:
            result = subprocess.run([self.spike, "--help"], 
                                    stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT,
                                    text=True, timeout=5)
            if "Spike RISC-V ISA Simulator" in result.stdout:
                print(f"✓ Spike simulator found: {self.spike}")
                return True
            else:
                raise FileNotFoundError
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired) as e:
            print(f"ERROR: Spike not found or not working")
            print(f"Attempted to use: {self.spike}")
            print("\nTroubleshooting:")
            print("  1. Check if spike is installed: Run 'spike --help' in your terminal")
            print("  2. Find spike location: Run 'which spike' or 'whereis spike'")
            print("  3. Specify path manually: python3 spike_sim.py --spike /path/to/spike simple_add.elf")
            print("  4. Use manual script: ./run_spike_manual.sh simple_add.elf")
            return False
    
    def run_simulation(self, elf_file, isa="rv32imac", log_file=None, 
                       debug=False, trace=False, timeout=30, mem_base=None, mem_size=None):
        """Run Spike simulation on ELF file"""
        if not os.path.exists(elf_file):
            print(f"ERROR: ELF file not found: {elf_file}")
            return False
        
        if log_file is None:
            log_file = elf_file.replace(".elf", "_spike.log")
        
        # Auto-detect memory configuration if not provided
        if mem_base is None or mem_size is None:
            detected_base, detected_size = self.detect_elf_memory_layout(elf_file)
            if detected_base and detected_size:
                if mem_base is None:
                    mem_base = detected_base
                if mem_size is None:
                    mem_size = detected_size
                print(f"✓ Auto-detected memory layout from ELF")
            else:
                # Fallback to Spike default
                if mem_base is None:
                    mem_base = "0x80000000"
                if mem_size is None:
                    mem_size = "0x10000000"
                print(f"⚠ Using default Spike memory layout")
        
        print(f"\n{'='*60}")
        print(f"Running Spike Simulation")
        print(f"ELF file: {elf_file}")
        print(f"ISA: {isa}")
        print(f"Memory: base={mem_base}, size={mem_size}")
        print(f"Log file: {log_file}")
        print(f"{'='*60}\n")
        
        # Build spike command
        cmd = [self.spike]
        
        # Add ISA specification
        cmd.extend(["--isa=" + isa])
        
        # Configure memory layout to match linker script
        # Format: base:size
        mem_config = f"{mem_base}:{mem_size}"
        cmd.extend(["-m" + mem_config])
        
        # Add debug mode if requested
        if debug:
            cmd.append("-d")
        
        # Add instruction trace if requested
        if trace:
            cmd.append("-l")
        
        # Add the ELF file
        cmd.append(elf_file)
        
        try:
            print(f"Running: {' '.join(cmd)}\n")
            start_time = time.time()
            
            # Run spike and capture output
            with open(log_file, "w") as f:
                result = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.STDOUT,
                    text=True,
                    timeout=timeout
                )
            
            elapsed_time = time.time() - start_time
            
            # Check result
            if result.returncode == 0:
                print(f"✓ Spike simulation completed successfully!")
            else:
                print(f"! Spike simulation finished with return code: {result.returncode}")
            
            print(f"✓ Execution time: {elapsed_time:.2f} seconds")
            print(f"✓ Log saved to: {log_file}")
            
            # Display log summary
            self.display_log_summary(log_file)
            
            return True
            
        except subprocess.TimeoutExpired:
            print(f"ERROR: Simulation timeout ({timeout}s)")
            return False
        except Exception as e:
            print(f"ERROR: Simulation failed: {str(e)}")
            return False
    
    def display_log_summary(self, log_file):
        """Display summary of simulation log"""
        if not os.path.exists(log_file):
            return
        
        try:
            with open(log_file, "r") as f:
                lines = f.readlines()
            
            print(f"\n{'='*60}")
            print(f"Spike Log Summary ({len(lines)} lines)")
            print(f"{'='*60}")
            
            # Show first few lines
            print("\nFirst 10 lines:")
            for i, line in enumerate(lines[:10]):
                print(f"  {line.rstrip()}")
            
            if len(lines) > 20:
                print("\n  ...")
                print("\nLast 10 lines:")
                for line in lines[-10:]:
                    print(f"  {line.rstrip()}")
            
            print(f"\n{'='*60}\n")
            
        except Exception as e:
            print(f"Could not read log file: {e}")

def main():
    parser = argparse.ArgumentParser(description="Run Spike RISC-V simulation")
    parser.add_argument("elf_file", help="Input ELF file to simulate")
    parser.add_argument("-o", "--output", help="Output log file name")
    parser.add_argument("--isa", default="rv32imac", help="RISC-V ISA (default: rv32imac)")
    parser.add_argument("-d", "--debug", action="store_true", help="Enable debug mode")
    parser.add_argument("-t", "--trace", action="store_true", help="Enable instruction trace")
    parser.add_argument("--timeout", type=int, default=30, help="Simulation timeout in seconds")
    parser.add_argument("--spike", help="Path to spike executable")
    parser.add_argument("--mem-base", default=None, help="Memory base address (default: auto-detect)")
    parser.add_argument("--mem-size", default=None, help="Memory size (default: auto-detect)")
    
    args = parser.parse_args()
    
    # Create simulator instance
    sim = SpikeSimulator(args.spike)
    
    # Check if spike is available
    if not sim.check_spike():
        sys.exit(1)
    
    # Run simulation
    success = sim.run_simulation(
        args.elf_file,
        args.isa,
        args.output,
        args.debug,
        args.trace,
        args.timeout,
        args.mem_base,
        args.mem_size
    )
    
    if success:
        print("\n✓ Spike simulation completed!")
        sys.exit(0)
    else:
        print("\n✗ Spike simulation failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
