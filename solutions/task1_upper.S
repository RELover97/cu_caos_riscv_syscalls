#include <asm/unistd.h>
#include <asm/errno.h>
.text
.globl _start
_start:
    # Задача 1: потоковая обработка, буфер ровно один байт.
    # s0 содержит адрес буфера на протяжении всего процесса.
    la   s0, byte
read_next:
    li   a0, 0             # stdin.
    mv   a1, s0            # Куда ядро запишет байт.
    li   a2, 1             # Не более одного байта.
    li   a7, __NR_read
    ecall
    li   t0, -EINTR
    beq  a0, t0, read_next # При EINTR повторяем чтение.
    bltz a0, fail          # Любая другая ошибка — статус 1.
    beqz a0, done          # EOF: новых байтов нет, вывод закончен.

    lbu  t0, 0(s0)         # Читаем байт БЕЗ знакового расширения (0..255).
    li   t1, 97            # ASCII 'a'.
    bltu t0, t1, write_byte # Ниже 'a': ничего не меняем.
    li   t1, 122           # ASCII 'z'.
    bgtu t0, t1, write_byte # Выше 'z': ничего не меняем.
    addi t0, t0, -32       # 'a'..'z' -> 'A'..'Z'.
    sb   t0, 0(s0)         # Перезаписываем тот же байт в памяти.
write_byte:
    li   a0, 1             # stdout.
    mv   a1, s0            # Адрес буфера, не значение символа.
    li   a2, 1             # Ровно один байт.
    li   a7, __NR_write
    ecall
    li   t0, -EINTR
    beq  a0, t0, write_byte # Повторяем запись того же байта, не новое чтение.
    li   t0, 1
    bne  a0, t0, fail      # При count=1 успех только при результате 1.
    j    read_next         # Переходим к следующему входному байту.
done:
    li   a0, 0
    j    finish
fail:
    li   a0, 1
finish:
    li   a7, __NR_exit_group
    ecall
.bss
byte: .space 1              # Перезаписываемый буфер, исходно заполнен нулём.
