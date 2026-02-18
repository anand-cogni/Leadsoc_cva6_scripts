# 🚀 RISC-V Simulation - Complete Python Workflow

## 📌 Overview

**Complete modular simulation environment with automated workflow support.**

This directory contains 5 Python scripts for RISC-V CVA6 simulation and verification:

| Script | Purpose | Use When |
|--------|---------|----------|
| `run_all.py` | **Automated workflow** (all 4 steps) | Quick testing, regression |
| `compile_to_elf.py` | Compile C to RISC-V ELF | Manual control needed |
| `spike_sim.py` | Spike ISS simulation | Software-only testing |
| `rtl_sim.py` | CVA6 RTL simulation | Hardware verification |
| `compare_logs.py` | Enhanced log comparison | Detailed analysis |

**Two Ways to Work:**
1. **Automated:** `python3 run_all.py <test.c>` - One command, complete flow
2. **Manual:** Run each script individually for fine control

---

## ⚡ Quick Start

### **Fastest Way (Automated):**

```bash
# One command - complete workflow!
python3 run_all.py simple_add.c

# Fast test (skip RTL, ~2 seconds)
python3 run_all.py simple_add.c --skip-rtl

# With all features (CSV + report)
python3 run_all.py simple_add.c --csv --report -v
```

### **Manual Control (Step by Step):**

```bash
# Step 1: Compile
python3 compile_to_elf.py simple_add.c

# Step 2: Spike simulation
python3 spike_sim.py simple_add.elf

# Step 3: RTL simulation
python3 rtl_sim.py simple_add.elf

# Step 4: Compare with features
python3 compare_logs.py simple_add_spike.log simple_add_rtl.log --csv --report
```

---

## 📂 Directory Structure

```
ld_scrips/
├── run_all.py           - Automated workflow (NEW!)
├── compile_to_elf.py    - Compile C to RISC-V ELF
├── spike_sim.py         - Spike ISS simulation
├── rtl_sim.py           - CVA6 RTL simulation
├── compare_logs.py      - Enhanced log comparison
├── link_spike.ld        - Linker script
├── simple_add.c         - Example test
└── README.md            - This file
```

---

## 🤖 Automated Workflow: run_all.py

### **What It Does:**

Runs all 4 steps automatically:
1. ✅ Compile C to RISC-V ELF
2. ✅ Run Spike ISS simulation
3. ✅ Run CVA6 RTL simulation (5-15 min)
4. ✅ Compare logs with enhanced comparison

### **Basic Usage:**

```bash
# Complete flow (all 4 steps)
python3 run_all.py <your_test.c>
```

### **Options:**

```bash
--skip-rtl    # Skip RTL simulation (only Compile + Spike, ~2 seconds)
--csv         # Export comparison results to CSV format
--report      # Generate detailed comparison report file
-v            # Verbose output with progress indicators
--help        # Show detailed help
```

### **Common Examples:**

```bash
# Example 1: Full verification (all 4 steps, ~10 minutes)
python3 run_all.py simple_add.c

# Example 2: Fast functional test (skip RTL, ~2 seconds)
python3 run_all.py test.c --skip-rtl

# Example 3: With CSV export for analysis
python3 run_all.py test.c --csv

# Example 4: With detailed report
python3 run_all.py test.c --report

# Example 5: All features (CSV + report + verbose)
python3 run_all.py test.c --csv --report -v

# Example 6: Fast test with all features
python3 run_all.py test.c --skip-rtl --csv --report -v
```

### **Output Example:**

```
######################################################################
# Complete RISC-V Simulation Flow
# Source: simple_add.c
######################################################################

[1/4] Compiling C code to ELF...
✓ Compilation completed successfully! (0.2s)

[2/4] Running Spike simulation...
✓ Spike Simulation completed successfully! (0.1s)

[3/4] Running RTL simulation...
⏳ This may take 5-15 minutes...
✓ RTL Simulation completed successfully! (450.0s)

[4/4] Comparing logs...
✓ Log Comparison completed successfully! (0.1s)

######################################################################
# Flow Complete!
# Total time: 450.4 seconds (7.5 minutes)
#
# Generated files:
#   ELF:       simple_add.elf
#   Disassembly: simple_add.dump
#   Spike log: simple_add_spike.log
#   RTL log:   simple_add_rtl.log
#   CSV files: simple_add_spike.csv, simple_add_rtl.csv
#   Report:    simple_add_comparison_report.txt
######################################################################

✅ SIMULATION FLOW COMPLETED SUCCESSFULLY!
```

### **When to Use run_all.py:**

| Use Case | Command | Time |
|----------|---------|------|
| **Quick functional test** | `python3 run_all.py test.c --skip-rtl` | ~2 sec |
| **Full RTL verification** | `python3 run_all.py test.c` | ~10 min |
| **Regression testing** | `python3 run_all.py test.c --csv --report` | ~10 min |
| **Batch testing** | Loop with run_all.py | Varies |

### **When to Use Manual Scripts:**

- Learning and understanding each step
- Debugging specific components
- Custom workflows
- Advanced configuration needs
- Running only specific steps (e.g., just Spike)

---

## 📝 Manual Workflow Details

### **Step 1: Compilation (compile_to_elf.py)**

Compiles C code to RISC-V ELF binary.

```bash
# Basic usage
python3 compile_to_elf.py simple_add.c

# Custom output name
python3 compile_to_elf.py test.c -o my_program.elf

# Custom linker script
python3 compile_to_elf.py test.c -T custom_link.ld

# Different architecture
python3 compile_to_elf.py test.c --march rv32imc --mabi ilp32
```

**Generates:**
- `<name>.elf` - Compiled RISC-V binary
- `<name>.dump` - Disassembly listing

**Time:** < 1 second

---

### **Step 2: Spike Simulation (spike_sim.py)**

Runs Spike ISS (Instruction Set Simulator).

```bash
# Basic usage
python3 spike_sim.py simple_add.elf

# Custom log file
python3 spike_sim.py program.elf -o custom_spike.log

# Custom timeout (seconds)
python3 spike_sim.py program.elf --timeout 10
```

**Generates:**
- `<name>_spike.log` - Spike execution trace

**Time:** 1-2 seconds

**Use for:**
- Fast functional verification
- Software development
- ISA-level testing
- Golden reference

---

### **Step 3: RTL Simulation (rtl_sim.py)**

Runs CVA6 RTL simulation using Verilator.

```bash
# Basic usage
python3 rtl_sim.py simple_add.elf

# Custom log file
python3 rtl_sim.py program.elf -o custom_rtl.log

# Custom timeout (seconds)
python3 rtl_sim.py program.elf --timeout 600
```

**Generates:**
- `<name>_rtl.log` - RTL execution trace
- `<name>_rtl.vcd` - Waveform dump

**Time:** 5-15 minutes (first run builds Verilator model)

**Use for:**
- Hardware verification
- RTL bug detection
- Performance analysis
- Final validation

---

### **Step 4: Log Comparison (compare_logs.py)**

Enhanced comparison with CVA6-style professional features.

#### **Basic Comparison:**

```bash
python3 compare_logs.py simple_add_spike.log simple_add_rtl.log
```

#### **With CSV Export:**

```bash
python3 compare_logs.py spike.log rtl.log --csv
```
**Creates:** `*_spike.csv`, `*_rtl.csv` for external analysis

#### **With Report File:**

```bash
python3 compare_logs.py spike.log rtl.log --report report.txt
```
**Creates:** Detailed comparison report

#### **Verbose Mode:**

```bash
python3 compare_logs.py spike.log rtl.log -v
```
**Shows:** Progress indicators, debug information

#### **All Features:**

```bash
python3 compare_logs.py spike.log rtl.log --csv --report comparison.txt -v
```

### **What compare_logs.py Compares:**

✅ **Program Counter (PC)** - Instruction addresses  
✅ **Instruction Encoding** - Binary instruction values  
✅ **Register Writes** - All register updates (x0-x31)  
✅ **Memory Writes** - Memory store operations  
✅ **Complete Trace Data** - Full execution trace

### **Smart Normalization:**

- Handles different hex formats (0x10000 vs 0x0000000000010000)
- Normalizes whitespace differences
- Handles register name variations (x8 vs x 8)
- Intelligent value matching

### **Output Example:**

```
======================================================================
COMPARISON RESULTS
======================================================================
Total instructions compared: 15
Matches:                     15 (100.0%)
Mismatches:                  0 (0.0%)

✅ [PASSED] PERFECT MATCH: All instructions identical!
```

### **CSV Format:**

```csv
index,pc,instr,disasm,trace
0,0x10000,0x100413,"li s0, 1",core 0: 3 0x00010000 (0x00100413) x8 0x00000001
1,0x10004,0x1f41413,"slli s0, s0, 31",core 0: 3 0x00010004 (0x01f41413) x8 0x80000000
```

**Time:** < 1 second

---

## ⏱️ Performance Summary

| Operation | Time | Notes |
|-----------|------|-------|
| **Compilation** | < 1 sec | GCC compilation |
| **Spike simulation** | 1-2 sec | ISS execution |
| **RTL simulation** | 5-15 min | Verilator + CVA6 |
| **Log comparison** | < 1 sec | All features |
| **Full automated flow** | ~10 min | All 4 steps |
| **Fast test (--skip-rtl)** | ~2 sec | Compile + Spike only |

---

## 🎯 Use Case Scenarios

### **Scenario 1: Development & Debugging**

```bash
# Use manual steps for control
python3 compile_to_elf.py my_code.c
python3 spike_sim.py my_code.elf
# Fix bugs, iterate quickly
```

### **Scenario 2: Quick Functional Testing**

```bash
# Use automated workflow, skip RTL
python3 run_all.py test.c --skip-rtl
# Fast feedback in ~2 seconds
```

### **Scenario 3: Full RTL Verification**

```bash
# Use automated workflow, full flow
python3 run_all.py test.c --csv --report
# Complete verification with reports
```

### **Scenario 4: Regression Testing**

```bash
# Script multiple tests
for test in tests/*.c; do
    python3 run_all.py "$test" --csv --report
done
```

### **Scenario 5: Software-Only Testing**

```bash
# Just Spike, no RTL
python3 compile_to_elf.py sw_test.c
python3 spike_sim.py sw_test.elf
```

### **Scenario 6: Hardware-Only Testing**

```bash
# Already have ELF, just test RTL
python3 rtl_sim.py existing_program.elf
```

---

## 📊 Complete Workflow Example

### **Using Automated Workflow:**

```bash
$ cd ~/cva6/ld_scrips

$ python3 run_all.py simple_add.c --csv --report

INFO    : ✓ Compile script found
INFO    : ✓ Spike script found
INFO    : ✓ RTL script found
INFO    : ✓ Compare script found

[1/4] Compiling C code to ELF...
✓ Compilation successful!

[2/4] Running Spike simulation...
✓ Spike simulation completed!

[3/4] Running RTL simulation...
⏳ This may take 5-15 minutes...
✓ RTL simulation completed!

[4/4] Comparing logs...
INFO    : Parsing Spike log: simple_add_spike.log
INFO    : Parsed 15 Spike instructions
INFO    : Parsing RTL log: simple_add_rtl.log
INFO    : Parsed 16 RTL instructions
INFO    : Exporting Spike trace to CSV
INFO    : Exporting RTL trace to CSV
INFO    : Writing report: simple_add_comparison_report.txt

✅ [PASSED] PARTIAL MATCH: Instructions match but different counts

✅ SIMULATION FLOW COMPLETED SUCCESSFULLY!

# Generated files:
#   simple_add.elf
#   simple_add.dump
#   simple_add_spike.log
#   simple_add_rtl.log
#   simple_add_spike.csv
#   simple_add_rtl.csv
#   simple_add_comparison_report.txt
```

### **Using Manual Steps:**

```bash
$ cd ~/cva6/ld_scrips

$ python3 compile_to_elf.py simple_add.c
✓ Found RISC-V toolchain
✓ Compilation successful!
✓ ELF file created: simple_add.elf (4996 bytes)
✓ Disassembly generated: simple_add.dump

$ python3 spike_sim.py simple_add.elf
✓ Spike simulation completed successfully!
✓ Log saved to: simple_add_spike.log

$ python3 rtl_sim.py simple_add.elf
Running CVA6 RTL simulation...
✓ RTL simulation completed!
✓ RTL log saved to: simple_add_rtl.log

$ python3 compare_logs.py simple_add_spike.log simple_add_rtl.log --csv --report
INFO    : Comparing 15 instructions...
✅ [PASSED] PERFECT MATCH: All instructions identical!
✓ CSV files created
✓ Report saved to: comparison_report.txt
```

---

## 🆘 Troubleshooting

### **Problem: Compilation fails**

```bash
# Check toolchain
echo $RISCV_CC
/home/ls/riscv-toolchain/bin/riscv-none-elf-gcc

# Try with verbose
python3 compile_to_elf.py test.c -v
```

### **Problem: Spike simulation fails**

```bash
# Check Spike installation
which spike
/home/ls/cva6/tools/spike/bin/spike

# Run with custom timeout
python3 spike_sim.py test.elf --timeout 30
```

### **Problem: RTL simulation hangs**

```bash
# Check Verilator installation
verilator --version

# Try with longer timeout
python3 rtl_sim.py test.elf --timeout 1800  # 30 minutes
```

### **Problem: Comparison shows mismatches**

```bash
# Use verbose mode to see details
python3 compare_logs.py spike.log rtl.log -v

# Generate report for analysis
python3 compare_logs.py spike.log rtl.log --report detailed.txt
cat detailed.txt
```

---

## 📚 Command Reference

### **run_all.py:**
```bash
python3 run_all.py <test.c> [--skip-rtl] [--csv] [--report] [-v]
```

### **compile_to_elf.py:**
```bash
python3 compile_to_elf.py <test.c> [-o output.elf] [-T linker.ld]
```

### **spike_sim.py:**
```bash
python3 spike_sim.py <program.elf> [-o log.log] [--timeout seconds]
```

### **rtl_sim.py:**
```bash
python3 rtl_sim.py <program.elf> [-o log.log] [--timeout seconds]
```

### **compare_logs.py:**
```bash
python3 compare_logs.py <spike.log> <rtl.log> [--csv] [--report file] [-v]
```

### **Get Help:**
```bash
python3 <script>.py --help
```

---

## 💡 Pro Tips

1. **Fast Development:** Use `--skip-rtl` during development for quick iteration
2. **Final Validation:** Run full flow without `--skip-rtl` before committing
3. **Debugging:** Use manual scripts for fine-grained control
4. **Automation:** Use `run_all.py` for CI/CD and regression testing
5. **Analysis:** Use `--csv` flag to export data for external analysis tools
6. **Documentation:** Use `--report` flag to generate detailed reports
7. **Verbose Mode:** Use `-v` flag when debugging issues
8. **Batch Testing:** Create shell scripts that loop over test files

---

## 🎓 Summary

### **You Have:**

- ✅ **5 Python scripts** - 4 modular + 1 automated
- ✅ **Two workflows** - Automated (convenient) and Manual (control)
- ✅ **Professional features** - Logging, CSV export, reports
- ✅ **Complete comparison** - All instruction details (PC, encoding, registers, memory)
- ✅ **Smart normalization** - Handles format differences automatically
- ✅ **Comprehensive documentation** - Everything in one place

### **Quick Commands:**

```bash
# Automated (recommended for most cases)
python3 run_all.py test.c --skip-rtl        # Fast test
python3 run_all.py test.c                   # Full verification
python3 run_all.py test.c --csv --report    # With analysis

# Manual (when you need control)
python3 compile_to_elf.py test.c
python3 spike_sim.py test.elf
python3 rtl_sim.py test.elf
python3 compare_logs.py spike.log rtl.log --csv --report
```

---

**Your RISC-V CVA6 simulation environment is ready!** 🚀

**Start testing: `python3 run_all.py simple_add.c --skip-rtl`**

---

## 🔄 **Full C Runtime Boot Mode**

Your scripts are now configured for **FULL C RUNTIME BOOT** (100+ instructions) like CVA6's cva6.py.

### **Current Configuration:**
- ✅ Full C runtime enabled (no `-nostdlib -nostartfiles`)
- ✅ CVA6 BSP linker (`verif/bsp/link.ld`)
- ✅ File size: ~16KB (vs 5KB minimal)
- ✅ Boot sequence: 100+ instructions
- ⚠️ **Spike simulation disabled** (BSP ELF incompatible)
- ✅ **RTL simulation works** perfectly

### **Usage with Full Boot:**

```bash
# RTL simulation only (Spike won't work)
python3 rtl_sim.py simple_add.elf

# Automated workflow - skip Spike
python3 run_all.py simple_add.c --skip-rtl  # Will fail on Spike
# Better: Just run RTL directly after compile
python3 compile_to_elf.py simple_add.c
python3 rtl_sim.py simple_add.elf
```

### **Boot Sequence You'll See:**

1. **_start** @ 0x2c - C runtime entry
2. **Global pointer setup** - Initialize gp register
3. **Clear .bss** - Call memset (many instructions)
4. **Register exit handlers** - Call atexit
5. **Global constructors** - Call __libc_init_array (many instructions)
6. **Call main()** - Finally your code executes
7. **Exit** - Return from main, call exit()

**Total: 100+ instructions before main()!**

### **To Revert to Minimal Boot:**

If you want to go back to 6-instruction boot that works with Spike:

```bash
# Edit compile_to_elf.py:
# 1. Add back: "-nostdlib", "-nostartfiles" 
# 2. Change default linker to: /home/ls/cva6/ld_scrips/link_spike.ld
# 3. Add _start() function back to simple_add.c
```

---
