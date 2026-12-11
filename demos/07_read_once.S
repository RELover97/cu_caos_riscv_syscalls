#include <asm/unistd.h>
.text
.globl _start
_start:
    li   a0, 0             # stdin.
    la   a1, buf           # Ядро запишет байты по этому адресу.
    li   a2, 8             # Ёмкость буфера, не обещание прочитать 8 байт.
    li   a7, __NR_read
    ecall                  # a0 = результат; buf изменяется только при чтении.
    bltz a0, fail          # Отрицательный результат — ошибка.
    beqz a0, done          # 0 — EOF (при ненулевом count).
    mv   a2, a0            # Пишем только реально прочитанные байты!
    mv   s0, a0            # Сохраняем длину для проверки результата write.
    li   a0, 1             # stdout.
    la   a1, buf
    li   a7, __NR_write
    ecall
    bne  a0, s0, fail      # Демо не повторяет короткую запись.
done:
    li   a0, 0
    j    finish
fail:
    li   a0, 1
finish:
    li   a7, __NR_exit_group
    ecall
.bss
buf: .space 8               # Буфер в записываемой памяти, исходно нули.
