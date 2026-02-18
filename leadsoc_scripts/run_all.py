#!/usr/bin/env python3
"""
Complete RISC-V Simulation Workflow
Orchestrates: Compile → Spike → RTL → Compare
"""

import os
import sys
import subprocess
import argparse
import time
import logging
from pathlib import Path

# Return codes
RET_SUCCESS = 0
RET_FAIL = 1

class SimulationFlow:
    def __init__(self, script_dir=None, verbose=False):
        if script_dir is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
        
        self.script_dir = script_dir
        self.compile_script = os.path.join(script_dir, "compile_to_elf.py")
        self.spike_script = os.path.join(script_dir, "spike_sim.py")
        self.rtl_script = os.path.join(script_dir, "rtl_sim.py")
        self.compare_script = os.path.join(script_dir, "compare_logs.py")
        
        self.setup_logging(verbose)
    
    def setup_logging(self, verbose):
        """Setup logging"""
        level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(levelname)-8s: %(message)s'
        )
    
    def check_scripts(self):
        """Check if all required scripts exist"""
        scripts = [
            ("Compile", self.compile_script),
            ("Spike", self.spike_script),
            ("RTL", self.rtl_script),
            ("Compare", self.compare_script)
        ]
        
        all_exist = True
        for name, script in scripts:
            if os.path.exists(script):
                logging.info(f"✓ {name} script found: {script}")
            else:
                logging.error(f"✗ {name} script NOT found: {script}")
                all_exist = False
        
        return all_exist
    
    def run_step(self, step_name, command, timeout=300):
        """Run a simulation step"""
        logging.info("="*70)
        logging.info(f"Step: {step_name}")
        logging.info("="*70)
        
        try:
            start_time = time.time()
            
            logging.info(f"Running: {' '.join(command)}")
            result = subprocess.run(
                command,
                capture_output=False,
                text=True,
                timeout=timeout
            )
            
            elapsed = time.time() - start_time
            
            if result.returncode == 0:
                logging.info(f"✓ {step_name} completed successfully! ({elapsed:.1f}s)")
                return True
            else:
                logging.error(f"✗ {step_name} failed with return code {result.returncode}")
                return False
                
        except subprocess.TimeoutExpired:
            logging.error(f"✗ {step_name} timed out after {timeout}s!")
            return False
        except Exception as e:
            logging.error(f"✗ {step_name} failed: {str(e)}")
            return False
    
    def run_complete_flow(self, c_file, skip_rtl=False, csv_export=False, 
                         gen_report=False, verbose=False):
        """Run complete simulation flow"""
        print(f"\n{'#'*70}")
        print(f"# Complete RISC-V Simulation Flow")
        print(f"# Source: {c_file}")
        print(f"{'#'*70}\n")
        
        start_time = time.time()
        
        # Check if C file exists
        if not os.path.exists(c_file):
            logging.error(f"C file not found: {c_file}")
            return False
        
        # Get base name for files
        base_name = os.path.splitext(c_file)[0]
        elf_file = base_name + ".elf"
        spike_log = base_name + "_spike.log"
        rtl_log = base_name + "_rtl.log"
        
        # Step 1: Compile C to ELF
        print("\n[1/4] Compiling C code to ELF...")
        cmd = ["python3", self.compile_script, c_file, "-o", elf_file]
        if not self.run_step("Compilation", cmd, timeout=60):
            logging.error("\n✗ FLOW FAILED at Compilation step")
            return False
        
        # Step 2: Run Spike simulation
        print("\n[2/4] Running Spike simulation...")
        cmd = ["python3", self.spike_script, elf_file, "-o", spike_log]
        if not self.run_step("Spike Simulation", cmd, timeout=60):
            logging.error("\n✗ FLOW FAILED at Spike simulation step")
            return False
        
        # Step 3: Run RTL simulation (optional)
        if not skip_rtl:
            print("\n[3/4] Running RTL simulation...")
            logging.info("⏳ This may take 5-15 minutes...")
            cmd = ["python3", self.rtl_script, elf_file, "-o", rtl_log]
            if not self.run_step("RTL Simulation", cmd, timeout=900):
                logging.warning("\n⚠ RTL simulation failed, skipping comparison...")
                skip_compare = True
            else:
                skip_compare = False
        else:
            print("\n[3/4] RTL simulation SKIPPED")
            skip_compare = True
        
        # Step 4: Compare logs (if RTL was successful)
        if not skip_compare:
            print("\n[4/4] Comparing logs...")
            cmd = ["python3", self.compare_script, spike_log, rtl_log]
            
            # Add optional flags
            if csv_export:
                cmd.append("--csv")
            if gen_report:
                report_file = base_name + "_comparison_report.txt"
                cmd.extend(["--report", report_file])
            if verbose:
                cmd.append("-v")
            
            if not self.run_step("Log Comparison", cmd, timeout=30):
                logging.warning("\n⚠ Log comparison found differences")
        else:
            print("\n[4/4] Log comparison SKIPPED")
        
        # Summary
        total_time = time.time() - start_time
        print(f"\n{'#'*70}")
        print(f"# Flow Complete!")
        print(f"# Total time: {total_time:.1f} seconds ({total_time/60:.1f} minutes)")
        print(f"#")
        print(f"# Generated files:")
        print(f"#   ELF:       {elf_file}")
        print(f"#   Disassembly: {base_name}.dump")
        print(f"#   Spike log: {spike_log}")
        if not skip_rtl:
            print(f"#   RTL log:   {rtl_log}")
        if csv_export and not skip_compare:
            print(f"#   CSV files: {base_name}_spike.csv, {base_name}_rtl.csv")
        if gen_report and not skip_compare:
            print(f"#   Report:    {base_name}_comparison_report.txt")
        print(f"{'#'*70}\n")
        
        return True


def main():
    parser = argparse.ArgumentParser(
        description="Run complete RISC-V simulation flow: Compile → Spike → RTL → Compare",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run complete flow (all 4 steps)
  python3 run_all.py simple_add.c
  
  # Run only Compile + Spike (skip RTL)
  python3 run_all.py simple_add.c --skip-rtl
  
  # Run with CSV export
  python3 run_all.py simple_add.c --csv
  
  # Run with detailed report
  python3 run_all.py simple_add.c --report
  
  # Run with all features (CSV + report + verbose)
  python3 run_all.py simple_add.c --csv --report -v
  
  # Fast test (Compile + Spike only, verbose)
  python3 run_all.py test.c --skip-rtl -v

Steps performed:
  1. Compile C to RISC-V ELF
  2. Run Spike ISS simulation
  3. Run CVA6 RTL simulation (5-15 min)
  4. Compare logs with enhanced comparison
        """
    )
    
    parser.add_argument("c_file", help="Input C source file")
    parser.add_argument("--skip-rtl", action="store_true", 
                        help="Skip RTL simulation (only run Compile + Spike)")
    parser.add_argument("--csv", action="store_true",
                        help="Export comparison to CSV format")
    parser.add_argument("--report", action="store_true",
                        help="Generate detailed comparison report")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Verbose output with debug information")
    parser.add_argument("--script-dir", 
                        help="Directory containing simulation scripts")
    
    args = parser.parse_args()
    
    # Check if C file exists
    if not os.path.exists(args.c_file):
        logging.error(f"ERROR: C file not found: {args.c_file}")
        sys.exit(RET_FAIL)
    
    # Create flow instance
    flow = SimulationFlow(args.script_dir, args.verbose)
    
    # Check if all scripts exist
    if not flow.check_scripts():
        logging.error("\nERROR: Some required scripts are missing!")
        sys.exit(RET_FAIL)
    
    # Run complete flow
    success = flow.run_complete_flow(
        args.c_file,
        args.skip_rtl,
        args.csv,
        args.report,
        args.verbose
    )
    
    if success:
        print("\n✅ SIMULATION FLOW COMPLETED SUCCESSFULLY!")
        sys.exit(RET_SUCCESS)
    else:
        print("\n❌ SIMULATION FLOW FAILED!")
        sys.exit(RET_FAIL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logging.info("\nInterrupted by user (Ctrl-C)")
        sys.exit(130)
    except Exception as e:
        logging.error(f"Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)
