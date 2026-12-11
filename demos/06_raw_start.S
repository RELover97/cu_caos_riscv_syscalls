#include <asm/unistd.h>
.text
.globl _start
_start:
    li   a7, __NR_write    # write(1, msg, 14).
    li   a0, 1             # Стандартный поток вывода.
    la   a1, msg           # Указатель, а не содержимое строки.
    la   a2, msg_end       # Адрес сразу после последнего байта.
    sub  a2, a2, a1       # Разность адресов = длина (14 байт).
    ecall                  # a0 = число записанных байт или -errno.
    xori a0, a0, 14        # 0 при полной записи.
    snez a0, a0            # Иначе статус 1 (демо не повторяет запись).
    li   a7, __NR_exit_group # Завершаем весь процесс.
    ecall                  # У _start нет вызывающей функции, ret нельзя.
.section .rodata
msg: .ascii "Hello, world!\n" # Никакого скрытого NUL.
msg_end:
