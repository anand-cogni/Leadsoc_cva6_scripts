/*
 * Simple Addition Test for CVA6
 * With FULL C RUNTIME BOOT (100+ instructions)
 * 
 * This version will show complete boot sequence:
 * - Stack pointer initialization
 * - Global pointer setup
 * - .bss section clearing
 * - Global constructors
 * - Then call to main()
 */

#include <stdint.h>

// tohost/fromhost for simulation signaling
volatile uint64_t tohost = 0;
volatile uint64_t fromhost = 0;

#define TEST_PASS 1
#define TEST_FAIL 2

// Main function - called by C runtime AFTER full boot sequence
int main() {
    // Test 1: Basic addition (10 + 20 = 30)
    int a = 10;
    int b = 20;
    int result = a + b;
    
    // Store in a0 register for verification
    asm volatile ("mv a0, %0" : : "r" (result));
    
    // Test 2: Larger addition (100 + 250 = 350)
    int x = 100;
    int y = 250;
    int sum = x + y;
    
    // Store in a1 register for verification
    asm volatile ("mv a1, %0" : : "r" (sum));
    
    // Test 3: Additional test cases
    int test1 = 5 + 3;      // 8
    int test2 = 5 + 5;      // 10
    int test3 = 5 + 2;      // 7
    
    // Store test3 values in registers for verification
    asm volatile ("mv a2, %0" : : "r" (test1));  // Store test1 in a2
    asm volatile ("mv a3, %0" : : "r" (test2));  // Store test2 in a3
    asm volatile ("mv a4, %0" : : "r" (test3));  // Store test3 in a4
    
    // Verify all tests pass
    if (result == 30 && sum == 350 && 
        test1 == 8 && test2 == 10 && test3 == 7) {
        // Signal test pass to simulator
        tohost = TEST_PASS;
        return 0;  // Success
    }
    
    // Signal test failure
    tohost = TEST_FAIL;
    return 1;  // Failure
}
