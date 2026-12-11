#include <unistd.h>
#include <errno.h>

int main(void) {
    // Байт, а не символ Unicode: unsigned исключает знаковое расширение.
    unsigned char c;
    for (;;) {
        ssize_t n = read(0, &c, 1);
        if (n < 0 && errno == EINTR) continue;
        if (n < 0) return 1;
        if (n == 0) return 0;
        if (c >= 'a' && c <= 'z') c -= 'a' - 'A';
        do { n = write(1, &c, 1); } while (n < 0 && errno == EINTR);
        if (n != 1) return 1;
    }
}
