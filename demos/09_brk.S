#include <asm/unistd.h>
.text
.globl _start
_start:
    li   a0, 0             # brk(0): запрос текущего program break.
    li   a7, __NR_brk
    ecall
    mv   s0, a0            # Сохраняем старую границу B.
    li   t0, 4096          # Хотим 4096 дополнительных байт.
    add  s1, s0, t0        # Запрошенная новая граница B + 4096.
    mv   a0, s1
    li   a7, __NR_brk
    ecall
    bne  a0, s1, fail      # raw brk: сравнить возвращённый адрес с запросом.
    li   t0, 72            # ASCII 'H'.
    sb   t0, 0(s0)         # Первый байт нового диапазона [B, B+4096).
    li   t0, 10            # '\n'.
    sb   t0, 1(s0)
    li   a0, 1             # Печатаем два байта из выделенной области.
    mv   a1, s0
    li   a2, 2
    li   a7, __NR_write
    ecall
    li   t0, 2
    bne  a0, t0, fail
    mv   a0, s0            # Возвращаем старый break; далее память не трогаем.
    li   a7, __NR_brk
    ecall
    bne  a0, s0, fail
    li   a0, 0
    j    finish
fail:
    li   a0, 1             # При завершении ядро освободит ресурсы процесса.
finish:
    li   a7, __NR_exit_group
    ecall
