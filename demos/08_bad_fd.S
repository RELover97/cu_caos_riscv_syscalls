#include <asm/unistd.h>
#include <asm/errno.h>
.text
.globl _start
_start:
    li   a0, -1            # Заведомо недействительный файловый дескриптор.
    la   a1, byte
    li   a2, 1
    li   a7, __NR_write
    ecall                  # В Linux a0 = -EBADF (обычно -9), не -1 + errno.
    li   t0, -EBADF
    xor  a0, a0, t0        # Статус 0, если получили ожидаемую ошибку.
    snez a0, a0
    li   a7, __NR_exit_group
    ecall
.section .rodata
byte: .byte 65
