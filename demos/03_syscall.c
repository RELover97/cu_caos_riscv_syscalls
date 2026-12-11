#define _GNU_SOURCE
#include <unistd.h>
#include <sys/syscall.h>

int main(void) {
    static const char msg[] = "Hello, world!\n";
    // SYS_write — номер из заголовков целевой ОС/архитектуры.
    // syscall — обычная вариативная функция libc, не инструкция.
    long n = syscall(SYS_write, STDOUT_FILENO, msg, sizeof msg - 1);
    return n != (long)(sizeof msg - 1);
}
