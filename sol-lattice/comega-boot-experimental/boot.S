.intel_syntax noprefix
.code16
.section .text
.global start

start:
    cli
    xor ax, ax
    mov ds, ax
    mov es, ax
    mov ss, ax
    mov sp, 0x7c00
    sti
    cld
    mov ax, 0x0003
    int 0x10
    mov si, offset banner
    call puts
prompt:
    mov si, offset prompt_text
    call puts
    mov di, offset input
    xor cx, cx
read_key:
    xor ax, ax
    int 0x16
    cmp al, 13
    je execute
    cmp al, 8
    je backspace
    cmp al, 32
    jb read_key
    cmp al, 126
    ja read_key
    cmp cx, 31
    jae read_key
    stosb
    inc cx
    call putc
    jmp read_key
backspace:
    jcxz read_key
    dec di
    dec cx
    mov al, 8
    call putc
    mov al, 32
    call putc
    mov al, 8
    call putc
    jmp read_key
execute:
    mov byte ptr [di], 0
    mov si, offset newline
    call puts
    mov si, offset input
    mov di, offset cmd_help
    call equal
    je help
    mov si, offset input
    mov di, offset cmd_about
    call equal
    je about
    mov si, offset input
    mov di, offset cmd_clear
    call equal
    je clear
    mov si, offset input
    mov di, offset cmd_halt
    call equal
    je halt
    cmp byte ptr [input], 0
    je prompt
    mov si, offset unknown_text
    call puts
    jmp prompt
help:
    mov si, offset help_text
    call puts
    jmp prompt
about:
    mov si, offset about_text
    call puts
    jmp prompt
clear:
    mov ax, 0x0003
    int 0x10
    jmp prompt
halt:
    mov si, offset halt_text
    call puts
    cli
halt_loop:
    hlt
    jmp halt_loop

equal:
    lodsb
    scasb
    jne equal_end
    test al, al
    jne equal
equal_end:
    ret
puts:
    lodsb
    test al, al
    jz puts_end
    call putc
    jmp puts
puts_end:
    ret
putc:
    push ax
    push bx
    mov ah, 0x0e
    mov bx, 7
    int 0x10
    pop bx
    pop ax
    ret

banner: .asciz "C Omega boot prototype\r\n"
prompt_text: .asciz "comega> "
newline: .asciz "\r\n"
cmd_help: .asciz "help"
cmd_about: .asciz "about"
cmd_clear: .asciz "clear"
cmd_halt: .asciz "halt"
help_text: .asciz "help about clear halt\r\n"
about_text: .asciz "Experimental; no lattice core or hardware control.\r\n"
halt_text: .asciz "Halted.\r\n"
unknown_text: .asciz "Unknown command. Type help.\r\n"
input: .space 32
.org 510
.word 0xaa55
