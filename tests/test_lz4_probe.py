from __future__ import annotations

import testgres
from src.init_helpers import Init


def test_non_elf_is_false(tmp_path):
    path = tmp_path / 'postgres'
    path.write_text('#!/bin/sh\n')
    assert Init._lz4_enabled_posix(testgres.LocalOperations(), str(path)) is False


def test_elf_uses_ldd(monkeypatch, tmp_path):
    path = tmp_path / 'postgres'
    path.write_bytes(b'\x7fELFfake')
    os_ops = testgres.LocalOperations()
    monkeypatch.setattr(
        os_ops, 'exec_command',
        lambda cmd, **kwargs: 'liblz4.so.1 => /lib/liblz4.so.1\n')
    assert Init._lz4_enabled_posix(os_ops, str(path)) is True


def test_ldd_failure_is_false(monkeypatch, tmp_path):
    path = tmp_path / 'postgres'
    path.write_bytes(b'\x7fELFfake')
    os_ops = testgres.LocalOperations()

    def exec_command(cmd, **kwargs):
        raise testgres.ExecUtilException('ldd: not a dynamic executable')

    monkeypatch.setattr(os_ops, 'exec_command', exec_command)
    assert Init._lz4_enabled_posix(os_ops, str(path)) is False
