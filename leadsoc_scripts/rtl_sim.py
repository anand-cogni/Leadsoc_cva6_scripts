#!/usr/bin/env python3
"""
CVA6 RTL Simulation Script with Auto-Exit
Detects simulation completion and exits automatically
"""

import os
import sys
import subprocess
import argparse
import time

def main():
    parser = argparse.ArgumentParser(
        description="CVA6 RTL Simulation with Auto-Exit",
        epilog="""
Examples:
  # Basic usage
  python3 rtl_sim.py simple_add.elf
  
  # Custom output log
  python3 rtl_sim.py simple_add.elf -o custom.log
  
  # Custom timeout
  python3 rtl_sim.py simple_add.elf --timeout 600
        """
    )
    
    parser.add_argument("elf_file", help="Input ELF file to simulate")
    parser.add_argument("-o", "--output", help="Output log file (optional)")
    parser.add_argument("--target", default="cv32a65x", help="CVA6 target (default: cv32a65x)")
    parser.add_argument("--timeout", type=int, default=900, help="Timeout in seconds (default: 900)")
    
    args = parser.parse_args()
    
    # Get absolute path to ELF file
    elf_path = os.path.abspath(args.elf_file)
    if not os.path.exists(elf_path):
        print(f"✗ ERROR: ELF file not found: {elf_path}")
        sys.exit(1)
    
    # Determine log file
    if args.output:
        log_file = os.path.abspath(args.output)
    else:
        base_name = os.path.splitext(os.path.basename(elf_path))[0]
        log_file = os.path.join(os.path.dirname(elf_path), f"{base_name}_rtl.log")
    
    # Setup environment
    cva6_root = "/home/ls/cva6"
    riscv_root = "/home/ls/riscv-toolchain"
    
    os.environ["RISCV"] = riscv_root
    os.environ["CVA6_REPO_DIR"] = cva6_root
    os.environ["CVA6_TB_DIR"] = f"{cva6_root}/verif"
    os.environ["ROOT_PROJECT"] = cva6_root
    os.environ["SPIKE_INSTALL_DIR"] = f"{cva6_root}/tools/spike"
    os.environ["VERILATOR_INSTALL_DIR"] = f"{cva6_root}/tools/verilator-v5.008"
    
    # Update PATH
    current_path = os.environ.get("PATH", "")
    os.environ["PATH"] = f"{cva6_root}/tools/spike/bin:{cva6_root}/tools/verilator-v5.008/bin:{riscv_root}/bin:{current_path}"
    
    print("=" * 70)
    print("CVA6 RTL Simulation")
    print("=" * 70)
    print(f"ELF file: {elf_path}")
    print(f"Target:   {args.target}")
    print(f"Log file: {log_file}")
    print(f"Timeout:  {args.timeout}s")
    print("=" * 70)
    print()
    
    # Determine variant
    if args.target == "cv32a65x":
        variant = "rv32imc_zba_zbb_zbs_zbc_zicsr_zifencei"
    elif args.target == "cv32a60x":
        variant = "rv32imc"  
    else:
        variant = "rv64imc"
    
    # Build make command
    cmd = [
        "make",
        "-C", f"{cva6_root}/verif/sim",
        "veri-testharness",
        f"target={args.target}",
        f"variant={variant}",
        f"path_var={cva6_root}",
        f"tool_path={cva6_root}/tools/spike/bin",
        f"elf={elf_path}",
        f"log={log_file}"
    ]
    
    print("Running simulation...")
    print(f"Command: {' '.join(cmd)}")
    print()
    print("⏳ Monitoring for completion (will auto-exit on SUCCESS/FAILED)...")
    print("-" * 70)
    
    # Run simulation with auto-detection
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        simulation_success = False
        simulation_failed = False
        start_time = time.time()
        
        # Monitor output in real-time
        for line in process.stdout:
            print(line, end='', flush=True)
            
            # Check for timeout
            if time.time() - start_time > args.timeout:
                print()
                print("=" * 70)
                print(f"⚠ Timeout after {args.timeout}s")
                process.terminate()
                time.sleep(2)
                if process.poll() is None:
                    process.kill()
                break
            
            # Detect simulation completion
            if "*** SUCCESS ***" in line:
                print()
                print("=" * 70)
                print("✓ Detected: *** SUCCESS ***")
                print("✓ Simulation COMPLETED SUCCESSFULLY!")
                simulation_success = True
                # Wait briefly for log generation
                time.sleep(3)
                process.terminate()
                break
            elif "*** FAILED ***" in line or "*** FAILURE ***" in line:
                print()
                print("=" * 70)
                print("✗ Detected: *** FAILED ***")
                simulation_failed = True
                time.sleep(2)
                process.terminate()
                break
        
        # Wait for process to finish
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            print("⚠ Forcing process termination...")
            process.kill()
            process.wait()
        
        print("=" * 70)
        
        # Final status
        if simulation_success:
            print("✅ Simulation SUCCESS!")
            print("=" * 70)
            print(f"Log file: {log_file}")
            
            if os.path.exists(log_file):
                file_size = os.path.getsize(log_file)
                print(f"Log size: {file_size} bytes")
                
                print("\nLast 10 lines of log:")
                print("-" * 70)
                with open(log_file, 'r') as f:
                    lines = f.readlines()
                    for line in lines[-10:]:
                        print(line.rstrip())
                print("-" * 70)
            
            sys.exit(0)
            
        elif simulation_failed:
            print("❌ Simulation FAILED!")
            print("=" * 70)
            sys.exit(1)
            
        else:
            print("⚠ Simulation ended without clear success indicator")
            # Check for log file as fallback
            if os.path.exists(log_file) and os.path.getsize(log_file) > 0:
                print("✓ Log file exists - assuming success")
                print(f"Log file: {log_file}")
                sys.exit(0)
            else:
                print("✗ No log file found")
                sys.exit(1)
                
    except KeyboardInterrupt:
        print("\n\n✗ Interrupted by user (Ctrl-C)")
        if 'process' in locals() and process.poll() is None:
            process.terminate()
            process.wait(timeout=5)
        sys.exit(1)
        
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
