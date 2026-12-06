"""纯 Python 标准暴雪 MPQ v1 单文件写入器（标准 16KB 扇区分块 + Sector Offset Table，兼容 SC2 5.0 引擎）。"""
from __future__ import annotations

import struct
import zlib
from pathlib import Path

MPQ_FILE_COMPRESS = 0x00000200
MPQ_FILE_EXISTS = 0x80000000
SECTOR_SHIFT = 5
SECTOR_SIZE = 512 << SECTOR_SHIFT  # 16384 bytes (与原版 SC2Map 一致)


def _prepare_crypt_table() -> list[int]:
    seed = 0x00100001
    table = [0] * 0x500
    for i in range(256):
        idx = i
        for _ in range(5):
            seed = (seed * 125 + 3) % 0x2AAAAB
            t1 = (seed & 0xFFFF) << 16
            seed = (seed * 125 + 3) % 0x2AAAAB
            t2 = seed & 0xFFFF
            table[idx] = t1 | t2
            idx += 0x100
    return table


_CRYPT = _prepare_crypt_table()
_HASH_TYPE = {"TABLE_OFFSET": 0, "HASH_A": 1, "HASH_B": 2, "TABLE": 3}


def mpq_hash(name: str, hash_type: str) -> int:
    seed1 = 0x7FED7FED
    seed2 = 0xEEEEEEEE
    base = _HASH_TYPE[hash_type] << 8
    for b in name.upper().encode("utf-8"):
        seed1 = (_CRYPT[base + b] ^ (seed1 + seed2)) & 0xFFFFFFFF
        seed2 = (b + seed1 + seed2 + (seed2 << 5) + 3) & 0xFFFFFFFF
    return seed1


def mpq_encrypt(data: bytes, key: int) -> bytes:
    assert len(data) % 4 == 0
    seed1 = key & 0xFFFFFFFF
    seed2 = 0xEEEEEEEE
    out = bytearray(len(data))
    for i in range(0, len(data), 4):
        seed2 = (seed2 + _CRYPT[0x400 + (seed1 & 0xFF)]) & 0xFFFFFFFF
        plain = struct.unpack_from("<I", data, i)[0]
        cipher = (plain ^ (seed1 + seed2)) & 0xFFFFFFFF
        struct.pack_into("<I", out, i, cipher)
        seed1 = (((~seed1 << 0x15) + 0x11111111) | (seed1 >> 0x0B)) & 0xFFFFFFFF
        seed2 = (plain + seed2 + (seed2 << 5) + 3) & 0xFFFFFFFF
    return bytes(out)


def _next_power_of_two(n: int) -> int:
    p = 16
    while p < n:
        p <<= 1
    return p


def _pack_file_sectors(raw: bytes) -> tuple[bytes, int]:
    """按暴雪 MPQ 标准扇区格式封装单个文件（带 Sector Offset Table，flags = 0x80000200）。"""
    real_size = len(raw)
    if real_size == 0:
        return b"", MPQ_FILE_EXISTS

    num_sectors = (real_size + SECTOR_SIZE - 1) // SECTOR_SIZE
    offsets: list[int] = []
    payload = bytearray()
    cur = (num_sectors + 1) * 4

    for idx in range(num_sectors):
        chunk = raw[idx * SECTOR_SIZE : (idx + 1) * SECTOR_SIZE]
        offsets.append(cur)
        comp = b"\x02" + zlib.compress(chunk, level=6)
        # 暴雪规范：仅当压缩后严格小于原始块大小时才写压缩体，否则原样存储
        if len(comp) < len(chunk):
            payload.extend(comp)
            cur += len(comp)
        else:
            payload.extend(chunk)
            cur += len(chunk)
    offsets.append(cur)

    offset_table = struct.pack(f"<{len(offsets)}I", *offsets)
    return offset_table + bytes(payload), MPQ_FILE_EXISTS | MPQ_FILE_COMPRESS


def write_mpq(out_path: Path, files: dict[str, bytes], prefix_bytes: bytes = b"") -> None:
    """将 {相对路径: bytes} 打包为暴雪标准 MPQ v1 单文件（自动包含 (listfile) 并按 16KB 扇区分块压缩）。"""
    normalized: dict[str, bytes] = {}
    seen_lower: set[str] = set()
    for raw_name, payload in sorted(files.items()):
        name = raw_name.replace("/", "\\").strip("\\")
        if not name or name.casefold() in ("(listfile)", "(attributes)", "(signature)"):
            continue
        if name.casefold() in seen_lower:
            continue
        seen_lower.add(name.casefold())
        normalized[name] = payload

    listfile_bytes = ("\r\n".join(normalized.keys()) + "\r\n").encode("utf-8")
    all_entries: list[tuple[str, bytes]] = list(normalized.items()) + [("(listfile)", listfile_bytes)]

    block_count = len(all_entries)
    hash_count = _next_power_of_two(max(32, block_count * 2))

    hash_table: list[tuple[int, int, int, int, int]] = [
        (0xFFFFFFFF, 0xFFFFFFFF, 0xFFFF, 0xFFFF, 0xFFFFFFFF)
    ] * hash_count
    block_table: list[tuple[int, int, int, int]] = []

    header_size = 32
    data_chunks = bytearray()
    cur_offset = header_size

    for block_idx, (name, raw) in enumerate(all_entries):
        stored, flags = _pack_file_sectors(raw)
        archived_size = len(stored)
        block_table.append((cur_offset, archived_size, len(raw), flags))
        data_chunks.extend(stored)
        cur_offset += archived_size

        slot = mpq_hash(name, "TABLE_OFFSET") & (hash_count - 1)
        ha = mpq_hash(name, "HASH_A")
        hb = mpq_hash(name, "HASH_B")
        while hash_table[slot][4] != 0xFFFFFFFF:
            slot = (slot + 1) & (hash_count - 1)
        hash_table[slot] = (ha, hb, 0, 0, block_idx)

    hash_table_offset = cur_offset
    raw_hash = b"".join(struct.pack("<IIHHI", *e) for e in hash_table)
    enc_hash = mpq_encrypt(raw_hash, mpq_hash("(hash table)", "TABLE"))

    block_table_offset = hash_table_offset + len(enc_hash)
    raw_block = b"".join(struct.pack("<IIII", *e) for e in block_table)
    enc_block = mpq_encrypt(raw_block, mpq_hash("(block table)", "TABLE"))

    archive_size = block_table_offset + len(enc_block)
    header = struct.pack(
        "<4sIIHHIIII",
        b"MPQ\x1a",
        header_size,
        archive_size,
        0,             # format_version = 0 (MPQ v1)
        SECTOR_SHIFT,  # sector_size_shift = 5 (16KB)
        hash_table_offset,
        block_table_offset,
        hash_count,
        block_count,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("wb") as fh:
        if prefix_bytes:
            fh.write(prefix_bytes)
        fh.write(header)
        fh.write(data_chunks)
        fh.write(enc_hash)
        fh.write(enc_block)
