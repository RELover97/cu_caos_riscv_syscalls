#include <unistd.h>

int main(void) {
    static const char msg[] = "Hello, world!\n";
    // write — обёртка libc; длина задаётся в байтах, NUL не выводим.
    // Для короткой демонстрации считаем неполную запись ошибкой.
    ssize_t n = write(STDOUT_FILENO, msg, sizeof msg - 1);
    return n != (ssize_t)(sizeof msg - 1);
}
