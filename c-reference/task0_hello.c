#include <unistd.h>
#include <errno.h>

int main(void) {
    // C-эталон алгоритма; в ассемблере вместо write() выполняем ecall.
    static const char msg[] = "Hello, world!\n";
    const char *p = msg;
    size_t left = sizeof msg - 1;
    while (left) {
        ssize_t n = write(1, p, left);
        if (n < 0 && errno == EINTR) continue;
        if (n <= 0) return 1;
        p += n;
        left -= (size_t)n;
    }
    return 0;
}
