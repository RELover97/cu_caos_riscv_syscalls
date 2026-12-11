CROSS ?= riscv64-linux-gnu-
CC := $(CROSS)gcc
QEMU ?= qemu-riscv64
ARCH := -march=rv64gc -mabi=lp64d
CFLAGS := $(ARCH) -std=gnu11 -O2 -g -Wall -Wextra -fno-pie
LDFLAGS := -static -no-pie -Wl,--no-relax,-z,noexecstack
RAWFLAGS := $(ARCH) -g -fno-pie -fno-pic -nostdlib $(LDFLAGS) -Wl,-e,_start
CDEMOS := 01_puts 02_write 03_syscall 10_inline_basic 11_inline_operands 12_inline_write
ASMDEMOS := 04_call_syscall 05_ecall_main
RAWDEMOS := 06_raw_start 07_read_once 08_bad_fd 09_brk
TASKS := task0_hello task1_upper
ALL := $(addprefix build/,$(CDEMOS) $(ASMDEMOS) $(RAWDEMOS) $(TASKS))
.PHONY: all test clean trace sizes inline-asm
all: $(ALL)
build:
	mkdir -p $@
$(addprefix build/,$(CDEMOS)): build/%: demos/%.c | build
	$(CC) $(CFLAGS) $< $(LDFLAGS) -o $@
$(addprefix build/,$(ASMDEMOS)): build/%: demos/%.S | build
	$(CC) $(ARCH) -g -fno-pie -fno-pic $< $(LDFLAGS) -o $@
$(addprefix build/,$(RAWDEMOS)): build/%: demos/%.S | build
	$(CC) $(RAWFLAGS) $< -o $@
$(addprefix build/,$(TASKS)): build/%: solutions/%.S | build
	$(CC) $(RAWFLAGS) $< -o $@
inline-asm: | build
	$(CC) $(CFLAGS) -S demos/11_inline_operands.c -o build/11_inline_operands.s
	$(CC) $(CFLAGS) -S demos/12_inline_write.c -o build/12_inline_write.s
trace: build/01_puts build/06_raw_start
	$(QEMU) -strace build/01_puts
	$(QEMU) -strace build/06_raw_start
sizes: all
	$(CROSS)size build/01_puts build/02_write build/03_syscall build/04_call_syscall build/05_ecall_main build/06_raw_start
	wc -c build/01_puts build/06_raw_start
test: all
	python3 tests/test.py --qemu '$(QEMU)'
clean:
	rm -rf build

# Optional algorithm-level fault injection, without executing a real Linux syscall.
# Separate uncompressed binaries, so they cannot overwrite make all targets.
.PHONY: offline-test
offline-test:
	mkdir -p build/offline
	@set -e; for src in $(addprefix demos/,$(addsuffix .S,$(RAWDEMOS))) $(addprefix solutions/,$(addsuffix .S,$(TASKS))); do \
	  name=$$(basename "$$src" .S); \
	  $(CC) $(RAWFLAGS) -march=rv64g "$$src" -o "build/offline/$$name"; \
	done
	python3 tests/offline_rv64.py build/offline

# Intentionally illegal instruction: manual demonstration, not a normal test target.
build/00_privilege: demos/00_privilege.S | build
	$(CC) $(RAWFLAGS) $< -o $@
