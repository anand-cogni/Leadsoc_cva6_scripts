#!/usr/bin/env python3
"""
C Code to ELF Compilation Script
Compiles C programs to RISC-V ELF format
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

class RISCVCompiler:
    def __init__(self, riscv_toolchain_path="/home/ls/riscv-toolchain"):
        self.riscv_path = riscv_toolchain_path
        self.gcc = os.path.join(riscv_toolchain_path, "bin", "riscv-none-elf-gcc")
        self.objdump = os.path.join(riscv_toolchain_path, "bin", "riscv-none-elf-objdump")
        
    def check_toolchain(self):
        """Check if RISC-V toolchain is available"""
        if not os.path.exists(self.gcc):
            print(f"ERROR: RISC-V GCC not found at {self.gcc}")
            return False
        print(f"✓ Found RISC-V toolchain at {self.riscv_path}")
        return True
    
    def compile_c_to_elf(self, c_file, output_elf=None, linker_script=None, march="rv32imac", mabi="ilp32", optimize="-O2"):
        """Compile C file to RISC-V ELF"""
        if not os.path.exists(c_file):
            print(f"ERROR: C file not found: {c_file}")
            return False
        
        # Check if linker script exists
        if linker_script and not os.path.exists(linker_script):
            print(f"ERROR: Linker script not found: {linker_script}")
            return False
        
        if output_elf is None:
            output_elf = c_file.replace(".c", ".elf")
        
        print(f"\n{'='*60}")
        print(f"Compiling: {c_file}")
        print(f"Output: {output_elf}")
        print(f"Architecture: {march}, ABI: {mabi}")
        print(f"{'='*60}\n")
        
        # Compilation command
        cmd = [
            self.gcc,
            "-march=" + march,
            "-mabi=" + mabi,
            optimize,
            "-static",
            "-mcmodel=medany",
            "-fvisibility=hidden",
            "-nostdlib",
            "-nostartfiles",
        ]
        
        # Add linker script if provided
        if linker_script:
            cmd.extend(["-T", linker_script])
            print(f"Using linker script: {linker_script}")
        
        cmd.extend([c_file, "-o", output_elf])
        
        try:
            print(f"Running: {' '.join(cmd)}\n")
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            print("✓ Compilation successful!")
            
            # Check if ELF file was created
            if os.path.exists(output_elf):
                size = os.path.getsize(output_elf)
                print(f"✓ ELF file created: {output_elf} ({size} bytes)")
                
                # Generate disassembly
                self.generate_disassembly(output_elf)
                return True
            else:
                print("ERROR: ELF file not created")
                return False
                
        except subprocess.CalledProcessError as e:
            print(f"ERROR: Compilation failed!")
            print(f"Return code: {e.returncode}")
            print(f"STDOUT: {e.stdout}")
            print(f"STDERR: {e.stderr}")
            return False
    
    def generate_disassembly(self, elf_file):
        """Generate disassembly file from ELF"""
        dump_file = elf_file.replace(".elf", ".dump")
        
        cmd = [self.objdump, "-D", elf_file]
        
        try:
            with open(dump_file, "w") as f:
                result = subprocess.run(cmd, stdout=f, stderr=subprocess.PIPE, text=True, check=True)
            print(f"✓ Disassembly generated: {dump_file}")
            return True
        except subprocess.CalledProcessError as e:
            print(f"WARNING: Could not generate disassembly: {e.stderr}")
            return False

def main():
    parser = argparse.ArgumentParser(description="Compile C code to RISC-V ELF")
    parser.add_argument("c_file", help="Input C source file")
    parser.add_argument("-o", "--output", help="Output ELF file name")
    parser.add_argument("--march", default="rv32imac", help="RISC-V architecture (default: rv32imac)")
    parser.add_argument("--mabi", default="ilp32", help="RISC-V ABI (default: ilp32)")
    parser.add_argument("--optimize", default="-O2", help="Optimization level (default: -O2)")
    parser.add_argument("--toolchain", default="/home/ls/riscv-toolchain", 
                        help="RISC-V toolchain path")
    parser.add_argument("-T", "--linker-script", dest="linker_script",
                        default="/home/ls/cva6/leadsoc_scripts/link_spike.ld",
                        help="Path to linker script (.ld file, default: /home/ls/cva6/leadsoc_scripts/link_spike.ld)")
    
    args = parser.parse_args()
    
    # Create compiler instance
    compiler = RISCVCompiler(args.toolchain)
    
    # Check toolchain
    if not compiler.check_toolchain():
        sys.exit(1)
    
    # Compile
    success = compiler.compile_c_to_elf(
        args.c_file,
        args.output,
        args.linker_script,
        args.march,
        args.mabi,
        args.optimize
    )
    
    if success:
        print("\n✓ Compilation completed successfully!")
        sys.exit(0)
    else:
        print("\n✗ Compilation failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
