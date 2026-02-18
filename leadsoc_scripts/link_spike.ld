/* Linker script for Spike ISA simulator */
/* Places code at 0x80000000 (Spike's default DRAM) */

OUTPUT_ARCH(riscv)
ENTRY(_start)

MEMORY
{
    ram (rwxai) : ORIGIN = 0x80000000, LENGTH = 0x10000000  /* 256MB */
}

SECTIONS
{
    . = 0x80000000;
    
    .text : {
        *(.text.start)
        *(.text .text.*)
    } > ram
    
    .rodata : {
        *(.rodata .rodata.*)
    } > ram
    
    .data : {
        *(.data .data.*)
        *(.sdata .sdata.*)
    } > ram
    
    .bss : {
        __bss_start = .;
        *(.bss .bss.*)
        *(.sbss .sbss.*)
        *(COMMON)
        __bss_end = .;
    } > ram
    
    . = ALIGN(16);
    __stack_start = .;
    . = . + 0x10000;  /* 64KB stack */
    __stack_end = .;
    
    _end = .;
}
