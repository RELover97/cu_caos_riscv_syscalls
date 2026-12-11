#include <asm/unistd.h>
.text
.globl main
main:
    li   a7, __NR_write    # Номер в a7, не в a0!
    li   a0, 1             # fd = stdout.
    la   a1, msg           # Адрес первого байта.
    la   a2, msg_end       # Адрес сразу после последнего байта.
    sub  a2, a2, a1       # Разность адресов = длина (14 байт).
    ecall                  # Прямой вызов ядра; ra не изменяется.
    xori a0, a0, 14        # Проверяем результат записи.
    snez a0, a0            # main должен вернуть статус, а не число байтов.
    ret                    # CRT всё ещё есть; стек не нужен.
.section .rodata
msg: .ascii "Hello, world!\n"
msg_end:
