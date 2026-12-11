#include <asm/unistd.h>
#include <stdint.h>
#include <sys/types.h>
#include <stdio.h>
#include <errno.h>

// Это RAW Linux syscall, не обёртка libc write: возвращает -errno.
static ssize_t raw_write(int fd, const void *buf, size_t count) {
    // Фиксированные регистры нужны именно на границе extended asm.
    register long a0 asm("a0") = fd;
    register long a1 asm("a1") = (long)(uintptr_t)buf;
    register long a2 asm("a2") = (long)count;
    register long a7 asm("a7") = __NR_write;
    // +r: a0 содержит fd до ecall, результат после.
    // memory: ядро читает память через buf; компилятор обязан это учитывать.
    asm volatile("ecall" : "+r"(a0) : "r"(a1), "r"(a2), "r"(a7) : "memory");
    return a0;
}

int main(void) {
    // Явно создаём данные до ecall: проверяем наблюдаемый эффект memory clobber.
    char msg[] = "Hello, world!\n";
    ssize_t n = raw_write(1, msg, sizeof msg - 1);
    // errno не участвует: демонстрируем ошибку напрямую.
    ssize_t bad = raw_write(-1, msg, sizeof msg - 1);
    fprintf(stderr, "raw_write(-1) = %ld (expected %d)\n", (long)bad, -EBADF);
    return n != (ssize_t)(sizeof msg - 1) || bad != -EBADF;
}
