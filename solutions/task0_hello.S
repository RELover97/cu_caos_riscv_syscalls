#include <asm/unistd.h>
#include <asm/errno.h>
.text
.globl _start
_start:
    # Задача 0: напечатать 14 байт, включая '\n', без libc.
    # s0 — адрес ещё не записанного байта; s1 — число оставшихся байт.
    # Это _start, а не функция C: сохранять s0/s1 для вызывающего не нужно.
    la   s0, msg
    la   s1, msg_end       # Адрес сразу после последнего байта.
    sub  s1, s1, s0       # Разность адресов = длина (14 байт).
write_more:
    li   a0, 1             # fd = stdout.
    mv   a1, s0            # Начало остатка строки.
    mv   a2, s1            # Сколько байт ещё нужно вывести.
    li   a7, __NR_write
    ecall                  # a0 = записано байт либо отрицательный -errno.
    li   t0, -EINTR
    beq  a0, t0, write_more # Прервано до передачи данных: повторяем.
    blez a0, fail          # Ошибка / нет прогресса: не зацикливаемся.
    add  s0, s0, a0        # Пропускаем уже записанные байты.
    sub  s1, s1, a0        # Уменьшаем остаток.
    bnez s1, write_more    # Короткая запись — нормальная ситуация.
    li   a0, 0             # Успех.
    j    finish
fail:
    li   a0, 1             # Ошибка ввода-вывода.
finish:
    li   a7, __NR_exit_group
    ecall                  # Завершение процесса, не ret.
.section .rodata
msg: .ascii "Hello, world!\n"
msg_end:
