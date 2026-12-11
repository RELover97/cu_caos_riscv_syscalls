#include <stdio.h>

// Basic asm на глобальном уровне: создаём объект var1 в .data.
// pushsection/popsection восстанавливают предыдущую секцию.
asm(".pushsection .data\n"
    ".globl var1\n"
    "var1: .byte 0\n"
    ".popsection\n");
extern unsigned char var1; // Объект определён выше ассемблером.

int main(void) {
    // Basic asm внутри функции: безопасный пример без изменения регистров.
    asm("nop");
    printf("var1 = %u\n", (unsigned)var1);
    return 0;
}
