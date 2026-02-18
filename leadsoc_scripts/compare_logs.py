#!/usr/bin/env python3
"""
Compare Spike and RTL Simulation Logs
Enhanced version following CVA6 cva6.py structure  
"""

import os
import sys
import argparse
import re
import logging
import csv

# Return codes (following CVA6 convention)
RET_SUCCESS = 0
RET_FAIL = 1

class LogComparator:
    def __init__(self, verbose=False):
        self.spike_instructions = []
        self.rtl_instructions = []
        self.verbose = verbose
        self.setup_logging(verbose)
    
    def setup_logging(self, verbose):
        """Setup logging similar to CVA6"""
        level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(levelname)-8s: %(message)s'
        )
    
    def normalize_hex(self, hex_str):
        """Normalize hex string by converting to int and back"""
        try:
            return hex(int(hex_str, 16))
        except:
            return hex_str.lower()
    
    def normalize_trace(self, trace_str):
        """Normalize trace data for comparison"""
        if not trace_str:
            return None
        # Remove "core   0: " prefix
        normalized = re.sub(r'^core\s+\d+:\s+', '', trace_str)
        # Normalize whitespace
        normalized = ' '.join(normalized.split())
        # Normalize hex values
        def normalize_hex_in_text(match):
            return self.normalize_hex(match.group(0))
        normalized = re.sub(r'0x[0-9a-fA-F]+', normalize_hex_in_text, normalized)
        # Normalize register names: 'x 8' -> 'x8'
        normalized = re.sub(r'x\s+(\d+)', r'x\1', normalized)
        # Normalize 'mem' formatting
        normalized = re.sub(r'mem\s+', 'mem ', normalized)
        return normalized
    
    def parse_spike_log(self, log_file):
        """Parse Spike simulation log file"""
        logging.info(f"Parsing Spike log: {log_file}")
        if not os.path.exists(log_file):
            logging.error(f"Spike log not found: {log_file}")
            return False
        
        with open(log_file) as f:
            lines = f.readlines()
        
        instr_pattern = r"core\s+\d+:\s+(0x[0-9a-fA-F]+)\s+\((0x[0-9a-fA-F]+)\)\s+([^0-9].+)"
        trace_pattern = r"core\s+\d+:\s+3\s+(0x[0-9a-fA-F]+)\s+\((0x[0-9a-fA-F]+)\)\s+(.+)"
        
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.search(instr_pattern, line)
            if m:
                entry = {
                    'pc': self.normalize_hex(m.group(1)), 
                    'instr': self.normalize_hex(m.group(2)), 
                    'disasm': m.group(3).strip(),
                    'trace': None
                }
                
                if i + 1 < len(lines):
                    trace_m = re.search(trace_pattern, lines[i + 1])
                    if trace_m:
                        entry['trace'] = lines[i + 1].strip()
                        i += 1
                
                self.spike_instructions.append(entry)
            i += 1
        
        logging.info(f"Parsed {len(self.spike_instructions)} Spike instructions")
        return True
    
    def parse_rtl_log(self, log_file):
        """Parse RTL simulation log file"""
        logging.info(f"Parsing RTL log: {log_file}")
        if not os.path.exists(log_file):
            logging.error(f"RTL log not found: {log_file}")
            return False
        
        with open(log_file) as f:
            lines = f.readlines()
        
        instr_pattern = r"core\s+\d+:\s+(0x[0-9a-fA-F]+)\s+\((0x[0-9a-fA-F]+)\)\s+([^0-9].+)"
        trace_pattern = r"^3\s+(0x[0-9a-fA-F]+)\s+\((0x[0-9a-fA-F]+)\)\s+(.+)"
        
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.search(instr_pattern, line)
            if m:
                entry = {
                    'pc': self.normalize_hex(m.group(1)),
                    'instr': self.normalize_hex(m.group(2)),
                    'disasm': m.group(3).strip(),
                    'trace': None
                }
                
                if i + 1 < len(lines):
                    trace_m = re.search(trace_pattern, lines[i + 1])
                    if trace_m:
                        entry['trace'] = lines[i + 1].strip()
                        i += 1
                
                self.rtl_instructions.append(entry)
            i += 1
        
        logging.info(f"Parsed {len(self.rtl_instructions)} RTL instructions")
        return True
    
    def export_to_csv(self, instructions, csv_file, sim_type):
        """Export parsed instructions to CSV format (like CVA6)"""
        logging.info(f"Exporting {sim_type} trace to CSV: {csv_file}")
        try:
            with open(csv_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['index', 'pc', 'instr', 'disasm', 'trace'])
                
                for idx, ins in enumerate(instructions):
                    writer.writerow([
                        idx,
                        ins['pc'],
                        ins['instr'],
                        ins['disasm'],
                        ins.get('trace', '')
                    ])
            
            logging.info(f"CSV export completed: {csv_file}")
            return True
        except Exception as e:
            logging.error(f"Failed to export CSV: {e}")
            return False
    
    def compare(self, report_file=None):
        """Compare Spike and RTL logs with detailed reporting"""
        logging.info("="*70)
        logging.info("Starting detailed log comparison")
        logging.info("="*70)
        logging.info(f"Spike instructions: {len(self.spike_instructions)}")
        logging.info(f"RTL instructions:   {len(self.rtl_instructions)}")
        
        if len(self.spike_instructions) == 0 or len(self.rtl_instructions) == 0:
            logging.error("Cannot compare - one or both logs are empty!")
            return False, None
        
        min_len = min(len(self.spike_instructions), len(self.rtl_instructions))
        
        matches = 0
        mismatches = []
        
        logging.info(f"Comparing {min_len} instructions...")
        
        # Progress indicator for large traces
        progress_interval = max(min_len // 10, 1)
        
        for i in range(min_len):
            if self.verbose and i % progress_interval == 0 and i > 0:
                logging.debug(f"Progress: {i}/{min_len} ({100*i/min_len:.1f}%)")
            
            spike_ins = self.spike_instructions[i]
            rtl_ins = self.rtl_instructions[i]
            
            pc_match = spike_ins['pc'] == rtl_ins['pc']
            instr_match = spike_ins['instr'] == rtl_ins['instr']
            spike_trace_norm = self.normalize_trace(spike_ins['trace'])
            rtl_trace_norm = self.normalize_trace(rtl_ins['trace'])
            trace_match = spike_trace_norm == rtl_trace_norm
            
            if pc_match and instr_match and trace_match:
                matches += 1
            else:
                mismatches.append({
                    'index': i,
                    'spike': spike_ins,
                    'rtl': rtl_ins,
                    'pc_match': pc_match,
                    'instr_match': instr_match,
                    'trace_match': trace_match,
                    'spike_trace_norm': spike_trace_norm,
                    'rtl_trace_norm': rtl_trace_norm
                })
        
        match_rate = 100 * matches / min_len if min_len > 0 else 0
        
        # Report results
        print(f"\n{'='*70}")
        print(f"COMPARISON RESULTS")
        print(f"{'='*70}")
        print(f"Total instructions compared: {min_len}")
        print(f"Matches:                     {matches} ({match_rate:.1f}%)")
        print(f"Mismatches:                  {len(mismatches)} ({100*len(mismatches)/min_len:.1f}%)")
        
        count_diff = len(self.spike_instructions) != len(self.rtl_instructions)
        if count_diff:
            diff = abs(len(self.spike_instructions) - len(self.rtl_instructions))
            longer = "Spike" if len(self.spike_instructions) > len(self.rtl_instructions) else "RTL"
            print(f"\n⚠ WARNING: {longer} has {diff} more instructions!")
            logging.warning(f"{longer} has {diff} extra instructions")
        
        # Show mismatches or samples
        if mismatches:
            print(f"\n{'='*70}")
            print(f"First {min(5, len(mismatches))} Mismatches:")
            print(f"{'='*70}")
            for mismatch in mismatches[:5]:
                idx = mismatch['index']
                print(f"\n[Instruction #{idx}]")
                print(f"  Spike: {mismatch['spike']['pc']} ({mismatch['spike']['instr']}) {mismatch['spike']['disasm']}")
                print(f"  RTL:   {mismatch['rtl']['pc']} ({mismatch['rtl']['instr']}) {mismatch['rtl']['disasm']}")
                
                if not mismatch['pc_match']:
                    print(f"  ❌ PC mismatch!")
                if not mismatch['instr_match']:
                    print(f"  ❌ Instruction encoding mismatch!")
                if not mismatch['trace_match']:
                    print(f"  ❌ Trace data mismatch:")
                    print(f"      Spike: {mismatch['spike_trace_norm']}")
                    print(f"      RTL:   {mismatch['rtl_trace_norm']}")
        else:
            print(f"\n{'='*70}")
            print(f"Sample Matching Instructions (first 10):")
            print(f"{'='*70}")
            for i in range(min(10, min_len)):
                spike_ins = self.spike_instructions[i]
                trace_norm = self.normalize_trace(spike_ins['trace'])
                print(f"  [{i}] {spike_ins['pc']} ({spike_ins['instr']}) {spike_ins['disasm']}")
                if trace_norm:
                    print(f"       Trace: {trace_norm}")
        
        # Generate summary
        result_dict = {
            'total_compared': min_len,
            'matches': matches,
            'mismatches': len(mismatches),
            'match_rate': match_rate,
            'spike_count': len(self.spike_instructions),
            'rtl_count': len(self.rtl_instructions),
            'count_diff': count_diff
        }
        
        if report_file:
            self.write_report(report_file, result_dict, mismatches)
        
        # Final verdict
        print(f"\n{'='*70}")
        if matches == min_len and not count_diff:
            print("✅ [PASSED] PERFECT MATCH: All instructions identical!")
            logging.info("[PASSED] Perfect match")
            return True, result_dict
        elif matches == min_len:
            print(f"⚠ [PASSED] PARTIAL MATCH: Instructions match but different counts")
            logging.info(f"[PASSED] Partial match")
            return True, result_dict
        else:
            if match_rate >= 95:
                print(f"✅ [PASSED] MOSTLY MATCHED: {match_rate:.1f}%")
                logging.info(f"[PASSED] Mostly matched - {match_rate:.1f}%")
                return True, result_dict
            else:
                print(f"❌ [FAILED] MISMATCH: Only {match_rate:.1f}%")
                logging.error(f"[FAILED] Significant mismatch - {match_rate:.1f}%")
                return False, result_dict
    
    def write_report(self, report_file, results, mismatches):
        """Write comparison report to file (CVA6-style)"""
        logging.info(f"Writing report: {report_file}")
        try:
            with open(report_file, 'w') as f:
                f.write("="*70 + "\n")
                f.write("RISC-V Simulation Log Comparison Report\n")
                f.write("="*70 + "\n\n")
                
                f.write(f"Spike instructions: {results['spike_count']}\n")
                f.write(f"RTL instructions:   {results['rtl_count']}\n")
                f.write(f"Instructions compared: {results['total_compared']}\n\n")
                
                f.write(f"Matches:    {results['matches']} ({results['match_rate']:.1f}%)\n")
                f.write(f"Mismatches: {results['mismatches']}\n\n")
                
                if mismatches:
                    f.write("="*70 + "\n")
                    f.write(f"Mismatches ({len(mismatches)} total):\n")
                    f.write("="*70 + "\n\n")
                    for mismatch in mismatches:
                        idx = mismatch['index']
                        f.write(f"[Instruction #{idx}]\n")
                        f.write(f"  Spike: {mismatch['spike']['pc']} {mismatch['spike']['disasm']}\n")
                        f.write(f"  RTL:   {mismatch['rtl']['pc']} {mismatch['rtl']['disasm']}\n\n")
                
                f.write("="*70 + "\n")
                if results['match_rate'] == 100.0 and not results['count_diff']:
                    f.write("[PASSED] PERFECT MATCH\n")
                elif results['match_rate'] >= 95:
                    f.write(f"[PASSED] {results['match_rate']:.1f}%\n")
                else:
                    f.write(f"[FAILED] {results['match_rate']:.1f}%\n")
            
            logging.info(f"Report written: {report_file}")
            return True
        except Exception as e:
            logging.error(f"Failed to write report: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(
        description="Compare Spike and RTL simulation logs",
        epilog="""
Examples:
  python3 compare_logs.py spike.log rtl.log
  python3 compare_logs.py spike.log rtl.log --csv
  python3 compare_logs.py spike.log rtl.log --report report.txt -v
        """
    )
    
    parser.add_argument("spike_log", help="Spike simulation log file")
    parser.add_argument("rtl_log", help="RTL simulation log file")
    parser.add_argument("--csv", action="store_true",
                        help="Export parsed logs to CSV format")
    parser.add_argument("--report", type=str, default=None,
                        help="Write comparison report to file")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="Verbose output")
    
    args = parser.parse_args()
    
    comp = LogComparator(verbose=args.verbose)
    
    if not comp.parse_spike_log(args.spike_log):
        sys.exit(RET_FAIL)
    
    if not comp.parse_rtl_log(args.rtl_log):
        sys.exit(RET_FAIL)
    
    if args.csv:
        spike_csv = args.spike_log.replace('.log', '.csv')
        rtl_csv = args.rtl_log.replace('.log', '.csv')
        comp.export_to_csv(comp.spike_instructions, spike_csv, "Spike")
        comp.export_to_csv(comp.rtl_instructions, rtl_csv, "RTL")
    
    success, results = comp.compare(args.report)
    
    if success:
        print("\n✅ Comparison completed successfully!")
        sys.exit(RET_SUCCESS)
    else:
        print("\n❌ Comparison failed!")
        sys.exit(RET_FAIL)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logging.info("\nInterrupted by user")
        sys.exit(130)
    except Exception as e:
        logging.error(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)
