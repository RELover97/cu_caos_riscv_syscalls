#include <stdio.h>

int main(void) {
    // puts работает со строкой до NUL и сама добавляет '\n'.
    // Буфер stdio сбрасывается при нормальном завершении main.
    return puts("Hello, world!") == EOF;
}
