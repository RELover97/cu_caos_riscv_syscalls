#include <asm/unistd.h>
.text
.globl main
main:
    addi sp, sp, -16       # Стек выровнен; выделяем кадр для ra.
    sd   ra, 8(sp)         # call перезапишет адрес возврата в CRT.
    li   a0, __NR_write    # 1-й аргумент функции syscall: номер.
    li   a1, 1             # 2-й: stdout.
    la   a2, msg           # 3-й: адрес буфера.
    la   a3, msg_end       # Адрес сразу после последнего байта.
    sub  a3, a3, a2       # Разность адресов = длина (14 байт).
    call syscall           # libc переставляет аргументы и выполняет ecall.
    xori a0, a0, 14        # Ноль, только если записано ровно 14 байт.
    snez a0, a0            # Код завершения main: 0 или 1.
    ld   ra, 8(sp)         # Восстанавливаем адрес возврата.
    addi sp, sp, 16        # Освобождаем кадр.
    ret                    # Возвращаемся в CRT, который завершает процесс.
.section .rodata
msg: .ascii "Hello, world!\n"
msg_end:
