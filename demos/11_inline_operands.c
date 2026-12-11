#include <stdio.h>

static unsigned long add_regs(unsigned long x, unsigned long y) {
    unsigned long result;
    // Компилятор выбирает регистры: %0 = выход, %1 и %2 = входы.
    // Одной инструкции не нужен early-clobber: все входы читаются до записи.
    asm("add %0, %1, %2" : "=r"(result) : "r"(x), "r"(y));
    return result;
}

static void bump(unsigned char *p, unsigned long delta) {
    // t0 изменяется; память по адресу p читается и записывается.
    // Компилятор не должен размещать входы в t0.
    asm volatile("lbu t0, 0(%0)\n\t"
                 "add t0, t0, %1\n\t"
                 "sb t0, 0(%0)"
                 : : "r"(p), "r"(delta) : "t0", "memory");
}

static unsigned long increment(unsigned long value) {
    // +r — значение одновременно вход и выход; %0 используется дважды.
    asm("addi %0, %0, 1" : "+r"(value));
    return value;
}

static int is_zero(long x) {
    // asm goto объявляет переход в C: компилятор знает оба пути управления.
    asm goto("beqz %0, %l[zero]" : : "r"(x) : : zero);
    return 0;
zero:
    return 1;
}

int main(void) {
    unsigned char byte = 40;
    bump(&byte, 2);
    printf("sum=%lu, byte=%u, increment=%lu, zero=%d\n",
           add_regs(19, 23), (unsigned)byte, increment(41), is_zero(0));
    return 0;
}
