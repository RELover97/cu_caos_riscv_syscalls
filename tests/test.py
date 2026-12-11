#!/usr/bin/env python3
"""Byte-for-byte tests for real Linux/RV64 binaries under qemu-user."""
import argparse
import pathlib
import shlex
import subprocess
import random

ROOT = pathlib.Path(__file__).resolve().parents[1]

def cases():
    yield b''
    yield b'Hello, world!\n'
    yield b'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    yield b'`az{ AZ 09\n\t\r'
    yield b'\x00\x80\xffa\x00z'
    yield 'Привет, café, xyz\n'.encode()
    yield bytes(range(256))
    yield b'no newline'
    yield b'abc\n' * 1024
    yield random.Random(42).randbytes(4096)

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--qemu', default='qemu-riscv64')
    args = p.parse_args()
    def run(name, data=b''):
        return subprocess.run([*shlex.split(args.qemu), str(ROOT/'build'/name)], input=data,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    count = 0
    def check(name, data, expected, status=0):
        nonlocal count
        result = run(name, data)
        assert (result.returncode, result.stdout) == (status, expected), (name, data[:40], result.returncode, result.stdout[:80], result.stderr)
        count += 1
    for name in ['01_puts','02_write','03_syscall','04_call_syscall','05_ecall_main','06_raw_start','task0_hello','12_inline_write']:
        check(name, b'', b'Hello, world!\n')
    check('07_read_once', b'abc', b'abc')
    check('07_read_once', b'', b'')
    check('07_read_once', b'123456789', b'12345678')
    check('08_bad_fd', b'', b'')
    check('09_brk', b'', b'H\n')
    check('10_inline_basic', b'', b'var1 = 0\n')
    check('11_inline_operands', b'', b'sum=42, byte=42, increment=42, zero=1\n')
    for data in cases():
        check('task1_upper', data, data.upper())
    print(f'{count} QEMU tests passed')
if __name__ == '__main__':
    main()
