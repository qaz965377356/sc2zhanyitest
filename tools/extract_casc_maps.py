#!/usr/bin/env python3
"""纯 Python 离线暴雪 SC2 CASC (MNDX) 官方原版战役地图提取器（0 联网、直接读取本地 SC2Data）。"""
from __future__ import annotations

import argparse
import bisect
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TARGET_MAPS = {
    # 自由之翼 WoL (27 关)
    "traynor02.sc2map",
    "traynor03.sc2map",
    "thanson01.sc2map",
    "thanson02.sc2map",
    "thanson03a.sc2map",
    "thanson03b.sc2map",
    "ttychus01.sc2map",
    "ttychus02.sc2map",
    "ttychus03.sc2map",
    "ttychus04.sc2map",
    "ttychus05.sc2map",
    "ttosh01.sc2map",
    "ttosh02.sc2map",
    "ttosh03a.sc2map",
    "thorner01.sc2map",
    "thorner02.sc2map",
    "thorner03.sc2map",
    "thorner04.sc2map",
    "thorner05s.sc2map",
    "tvalerian01.sc2map",
    "tvalerian02a.sc2map",
    "tvalerian02b.sc2map",
    "tvalerian03.sc2map",
    "tzeratul01.sc2map",
    "tzeratul02.sc2map",
    "tzeratul03.sc2map",
    "tzeratul04.sc2map",
    # 虫群之心 HotS (4 关)
    "zexpedition01.sc2map",
    "zexpedition02.sc2map",
    "zhybrid02.sc2map",
    "zkorhal03.sc2map",
    # 虚空之遗 LotV (4 关)
    "paiur01.sc2map",
    "pshakuras01.sc2map",
    "pkorhal01.sc2map",
    "pkorhal02.sc2map",
}


# -----------------------------------------------------------------------------
# MNDX Reader (aligned with MIT CascLib CascRootFile_MNDX.cpp)
# -----------------------------------------------------------------------------
class ByteStream:
    def __init__(self, data: bytes, pos: int = 0) -> None:
        self.data = data
        self.pos = pos

    def read_u32(self) -> int:
        v = struct.unpack_from("<I", self.data, self.pos)[0]
        self.pos += 4
        return v

    def read_u64(self) -> int:
        v = struct.unpack_from("<Q", self.data, self.pos)[0]
        self.pos += 8
        return v

    def read_array_raw(self, elem_size: int) -> tuple[bytes, int]:
        nbytes = self.read_u64()
        assert nbytes % elem_size == 0
        raw = self.data[self.pos : self.pos + nbytes]
        self.pos += nbytes
        pad = (0 - nbytes) & 7
        self.pos += pad
        return raw, nbytes // elem_size

    def read_u32_array(self) -> list[int]:
        raw, cnt = self.read_array_raw(4)
        return list(struct.unpack(f"<{cnt}I", raw)) if cnt else []

    def read_bytes_array(self) -> bytes:
        raw, _ = self.read_array_raw(1)
        return raw


class BitEntryArray:
    def __init__(self, stream: ByteStream) -> None:
        self.items = stream.read_u32_array()
        self.bits_per_entry = stream.read_u32()
        self.entry_mask = stream.read_u32()
        self.total_entries = stream.read_u64()

    def get(self, idx: int) -> int:
        bit_pos = idx * self.bits_per_entry
        w = bit_pos >> 5
        s = bit_pos & 31
        if s + self.bits_per_entry > 32:
            val = ((self.items[w + 1] << (32 - s)) | (self.items[w] >> s)) & 0xFFFFFFFF
        else:
            val = self.items[w] >> s
        return val & self.entry_mask


class SparseArray:
    def __init__(self, stream: ByteStream) -> None:
        self.bits = stream.read_u32_array()
        self.total_count = stream.read_u32()
        self.valid_count = stream.read_u32()
        # 跳过 BaseVals (12B each), IndexToItem0 (4B each), IndexToItem1 (4B each)
        stream.read_array_raw(12)
        stream.read_array_raw(4)
        stream.read_array_raw(4)

        # 预计算每 32-bit word 之前的 1-bit 和 0-bit 前缀和，实现 O(1) rank / O(log N) select
        self.ones_prefix: list[int] = [0] * (len(self.bits) + 1)
        self.zeros_prefix: list[int] = [0] * (len(self.bits) + 1)
        ones = 0
        zeros = 0
        for i, w in enumerate(self.bits):
            c1 = w.bit_count()
            ones += c1
            zeros += 32 - c1
            self.ones_prefix[i + 1] = ones
            self.zeros_prefix[i + 1] = zeros

    def is_empty(self) -> bool:
        return self.total_count == 0

    def is_present(self, idx: int) -> bool:
        return bool((self.bits[idx >> 5] >> (idx & 31)) & 1)

    def rank1(self, idx: int) -> int:
        w = idx >> 5
        mask = (1 << (idx & 31)) - 1
        return self.ones_prefix[w] + (self.bits[w] & mask).bit_count()

    def select0(self, k: int) -> int:
        w = bisect.bisect_right(self.zeros_prefix, k) - 1
        rem = k - self.zeros_prefix[w]
        inv = (~self.bits[w]) & 0xFFFFFFFF
        # 找第 rem 个置位 (0-based)
        while rem > 0:
            inv &= inv - 1
            rem -= 1
        lsb = inv & -inv
        return (w << 5) + (lsb.bit_length() - 1)

    def select1(self, k: int) -> int:
        w = bisect.bisect_right(self.ones_prefix, k) - 1
        rem = k - self.ones_prefix[w]
        val = self.bits[w]
        while rem > 0:
            val &= val - 1
            rem -= 1
        lsb = val & -val
        return (w << 5) + (lsb.bit_length() - 1)


class NameFragTable:
    def __init__(self, stream: ByteStream) -> None:
        self.frags = stream.read_bytes_array()
        self.marks = SparseArray(stream)

    def copy_fragment(self, offset: int, out: bytearray) -> None:
        if self.marks.is_empty():
            end = self.frags.find(0, offset)
            if end < 0:
                end = len(self.frags)
            out.extend(self.frags[offset:end])
        else:
            p = offset
            while not self.marks.is_present(p):
                out.append(self.frags[p])
                p += 1


class FileNameDatabase:
    def __init__(self, stream: ByteStream) -> None:
        self.collision = SparseArray(stream)
        self.file_name_indexes = SparseArray(stream)
        self.collision_hi_indexes = SparseArray(stream)
        self.lo_bits = stream.read_bytes_array()
        self.hi_bits = BitEntryArray(stream)
        self.frag_table = NameFragTable(stream)
        self.child_db: FileNameDatabase | None = None
        if self.collision_hi_indexes.valid_count != 0 and len(self.frag_table.frags) == 0:
            self.child_db = FileNameDatabase(stream)
        raw_hash, hcnt = stream.read_array_raw(12)
        self.hash_table: list[tuple[int, int, int]] = [
            struct.unpack_from("<III", raw_hash, i * 12) for i in range(hcnt)
        ]
        self.hash_mask = hcnt - 1
        self.field_214 = stream.read_u32()
        _bitmask = stream.read_u32()

    def _copy_by_index(self, table_index: int, out: bytearray) -> None:
        while True:
            node_idx, next_idx, frag_off = self.hash_table[table_index & self.hash_mask]
            if table_index == next_idx:
                if (frag_off & 0xFFFFFF00) != 0xFFFFFF00:
                    if self.child_db is not None:
                        self.child_db._copy_by_index(frag_off, out)
                    else:
                        self.frag_table.copy_fragment(frag_off, out)
                else:
                    out.append(frag_off & 0xFF)
                table_index = node_idx
                if table_index == 0:
                    return
            else:
                if self.collision_hi_indexes.is_present(table_index):
                    hi_idx = self.collision_hi_indexes.rank1(table_index)
                    foff = (self.hi_bits.get(hi_idx) << 8) | self.lo_bits[table_index]
                    if self.child_db is not None:
                        self.child_db._copy_by_index(foff, out)
                    else:
                        self.frag_table.copy_fragment(foff, out)
                else:
                    out.append(self.lo_bits[table_index])
                if table_index <= self.field_214:
                    return
                table_index = (self.collision.select1(table_index) - table_index - 1) & 0xFFFFFFFF

    def enumerate_all(self) -> list[tuple[str, int]]:
        """深度优先遍历 MAR Trie，产出全部 (路径, FileNameIndex)。"""
        results: list[tuple[str, int]] = []
        path_buf = bytearray()
        # 栈元素: [lo_bits_idx, col_table_idx, buf_len, hi_bits_idx, fn_idx]
        stops: list[list[int]] = [[0, 0, 0, -1, -1]]
        item_count = 1

        if self.file_name_indexes.is_present(0):
            results.append(("", self.file_name_indexes.rank1(0)))

        while True:
            if item_count == len(stops):
                last = stops[-1]
                col_idx = self.collision.select0(last[0]) + 1
                stops.append([col_idx - last[0] - 1, col_idx, 0, -1, -1])

            stop = stops[item_count]
            cur_col = stop[1]
            stop[1] += 1
            if self.collision.is_present(cur_col):
                item_count += 1
                lo_idx = stop[0]
                if self.collision_hi_indexes.is_present(lo_idx):
                    if stop[3] == -1:
                        stop[3] = self.collision_hi_indexes.rank1(lo_idx)
                    else:
                        stop[3] += 1
                    foff = (self.hi_bits.get(stop[3]) << 8) | self.lo_bits[lo_idx]
                    if self.child_db is not None:
                        self.child_db._copy_by_index(foff, path_buf)
                    else:
                        self.frag_table.copy_fragment(foff, path_buf)
                else:
                    path_buf.append(self.lo_bits[lo_idx])

                stop[2] = len(path_buf)
                if self.file_name_indexes.is_present(lo_idx):
                    if stop[4] == -1:
                        stop[4] = self.file_name_indexes.rank1(lo_idx)
                    else:
                        stop[4] += 1
                    results.append((path_buf.decode("utf-8", errors="replace"), stop[4]))
            else:
                if item_count == 1:
                    break
                stops[item_count - 1][0] += 1
                prev_len = stops[item_count - 2][2]
                del path_buf[prev_len:]
                # 弹掉多余深层缓存槽位以防复用到旧状态
                del stops[item_count:]
                item_count -= 1

        return results


def load_mar_db(root_data: bytes, offset: int, size: int) -> FileNameDatabase:
    s = ByteStream(root_data[offset : offset + size])
    sig = s.read_u32()
    assert sig == 0x0052414D, f"Bad MAR signature: {sig:#x}"
    return FileNameDatabase(s)


# -----------------------------------------------------------------------------
# CASC Storage Reader
# -----------------------------------------------------------------------------
class LocalSC2CASC:
    def __init__(self, sc2_root: Path) -> None:
        self.sc2_root = sc2_root
        self.data_dir = sc2_root / "SC2Data" / "data"
        self.config_dir = sc2_root / "SC2Data" / "config"
        self._fhs: dict[int, object] = {}

        # 1. 读 .build.info 找 active build key
        lines = (sc2_root / ".build.info").read_text(encoding="utf-8", errors="replace").splitlines()
        headers = [h.split("!")[0].strip() for h in lines[0].split("|")]
        row = lines[1].split("|")
        binfo = dict(zip(headers, row))
        bkey = binfo["Build Key"].strip()

        cfg_file = self.config_dir / bkey[:2] / bkey[2:4] / bkey
        cfg: dict[str, str] = {}
        for line in cfg_file.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = [x.strip() for x in line.split("=", 1)]
                cfg[k] = v
        self.root_ckey = bytes.fromhex(cfg["root"].split()[0])
        self.encoding_ekey = bytes.fromhex(cfg["encoding"].split()[-1])

        # 2. 读最新 .idx 桶
        self.idx_map: dict[bytes, tuple[int, int, int]] = {}
        buckets: dict[str, tuple[int, Path]] = {}
        for p in self.data_dir.glob("*.idx"):
            b = p.name[:2]
            ver = int(p.name[2:10], 16)
            if b not in buckets or ver > buckets[b][0]:
                buckets[b] = (ver, p)
        for _, (_, p) in sorted(buckets.items()):
            raw = p.read_bytes()
            hdr_len = struct.unpack_from("<I", raw, 0)[0]
            pos = (8 + hdr_len + 0x0F) & ~0x0F
            entries_size = struct.unpack_from("<I", raw, pos)[0]
            pos += 8
            end = pos + entries_size
            while pos + 18 <= end:
                key9 = raw[pos : pos + 9]
                enc_off = int.from_bytes(raw[pos + 9 : pos + 14], "big")
                size = struct.unpack_from("<I", raw, pos + 14)[0]
                self.idx_map[key9] = (enc_off >> 30, enc_off & 0x3FFFFFFF, size)
                pos += 18

        # 3. 解析 encoding 表
        self.enc = self.read_blte(self.encoding_ekey)
        assert self.enc is not None
        (
            _magic,
            _ver,
            self.ckey_sz,
            self.ekey_sz,
            cpage_kb,
            _epage_kb,
            cpage_cnt,
            _epage_cnt,
            _unk,
            espec_sz,
        ) = struct.unpack_from(">2sBBBHHI IBI".replace(" ", ""), self.enc, 0)
        self.cpage_sz = cpage_kb * 1024
        idx_start = 22 + espec_sz
        self.pages_start = idx_start + cpage_cnt * (self.ckey_sz + 16)
        self.first_keys = [
            self.enc[idx_start + i * (self.ckey_sz + 16) : idx_start + i * (self.ckey_sz + 16) + self.ckey_sz]
            for i in range(cpage_cnt)
        ]

    def read_blte(self, ekey: bytes) -> bytes | None:
        k9 = ekey[:9]
        if k9 not in self.idx_map:
            return None
        arch_idx, arch_off, size = self.idx_map[k9]
        fh = self._fhs.get(arch_idx)
        if fh is None:
            fh = (self.data_dir / f"data.{arch_idx:03d}").open("rb")
            self._fhs[arch_idx] = fh
        fh.seek(arch_off + 30)
        blte = fh.read(size - 30)
        if blte[:4] != b"BLTE":
            return None
        hdr_sz = struct.unpack_from(">I", blte, 4)[0]
        if hdr_sz == 0:
            chunks = [(len(blte) - 8, 0)]
            off = 8
        else:
            n = int.from_bytes(blte[9:12], "big")
            chunks = [struct.unpack_from(">II", blte, 12 + i * 24) for i in range(n)]
            off = hdr_sz
        out = bytearray()
        for csz, _ in chunks:
            mode = blte[off : off + 1]
            body = blte[off + 1 : off + csz]
            if mode == b"N":
                out.extend(body)
            elif mode == b"Z":
                out.extend(zlib.decompress(body))
            else:
                raise RuntimeError(f"Unsupported BLTE mode: {mode!r}")
            off += csz
        return bytes(out)

    def ckey_to_ekey(self, ckey: bytes) -> bytes | None:
        pi = bisect.bisect_right(self.first_keys, ckey) - 1
        if pi < 0:
            return None
        p = self.pages_start + pi * self.cpage_sz
        pend = p + self.cpage_sz
        while p < pend:
            kcnt = self.enc[p]
            if kcnt == 0:
                break
            ck = self.enc[p + 6 : p + 6 + self.ckey_sz]
            ek_start = p + 6 + self.ckey_sz
            if ck == ckey:
                return self.enc[ek_start : ek_start + self.ekey_sz]
            p = ek_start + kcnt * self.ekey_sz
        return None

    def read_by_ckey(self, ckey: bytes) -> bytes | None:
        ekey = self.ckey_to_ekey(ckey)
        if not ekey:
            return None
        return self.read_blte(ekey)

    def close(self) -> None:
        for fh in self._fhs.values():
            fh.close()
        self._fhs.clear()


def extract_vanilla_maps(sc2_root: Path, out_dir: Path, target_maps: set[str]) -> None:
    print(f"[CASC] Opening local storage: {sc2_root}")
    casc = LocalSC2CASC(sc2_root)
    try:
        root_data = casc.read_by_ckey(casc.root_ckey)
        assert root_data and root_data[:4] == b"MNDX"
        _sig, hdr_ver, _fmt_ver = struct.unpack_from("<III", root_data, 0)
        pos = 12 + (8 if hdr_ver == 2 else 0)
        (
            mar_info_off,
            mar_info_cnt,
            mar_info_sz,
            ckey_off,
            ckey_cnt,
            fname_cnt,
            ckey_sz,
        ) = struct.unpack_from("<7I", root_data, pos)
        assert mar_info_cnt == 3 and mar_info_sz == 20 and ckey_sz == 24

        mar_infos = [
            struct.unpack_from("<IIIII", root_data, mar_info_off + i * 20) for i in range(3)
        ]
        # mar_info = (mar_index, data_size, data_size_hi, data_off, data_off_hi)
        print("[CASC] Parsing MAR_PACKAGE_NAMES...")
        pkg_db = load_mar_db(root_data, mar_infos[0][3], mar_infos[0][1])
        packages: dict[int, str] = {}
        for pname, pidx in pkg_db.enumerate_all():
            packages[pidx] = pname
        print(f"[CASC] Loaded {len(packages)} packages.")

        # 筛选包含目标战役地图的包，或者直接看哪些 package 名包含 .sc2map
        map_pkg_ids: dict[int, tuple[str, str]] = {}
        for pidx, pname in packages.items():
            low = pname.replace("\\", "/").lower()
            for tm in target_maps:
                if low.endswith("/" + tm) or low == tm:
                    map_pkg_ids[pidx] = (tm, pname)
                    break

        print(f"[CASC] Matched target map packages ({len(map_pkg_ids)}):")
        for pidx, (tm, pname) in sorted(map_pkg_ids.items()):
            print(f"       pkg#{pidx}: {pname}")

        # 构建 FileNameIndex -> CKey 起始索引表
        print(f"[CASC] Indexing {ckey_cnt} CKey entries across {fname_cnt} file names...")
        fn_to_ckey_start: list[int] = [0]
        for i in range(ckey_cnt):
            flags = struct.unpack_from("<I", root_data, ckey_off + i * 24)[0]
            if flags & 0x80000000:
                fn_to_ckey_start.append(i + 1)

        # 遍历 MAR_STRIPPED_NAMES，凡属于目标 map package 的全部提取！
        print("[CASC] Scanning MAR_STRIPPED_NAMES and extracting map files...")
        stripped_db = load_mar_db(root_data, mar_infos[1][3], mar_infos[1][1])
        extracted_counts: dict[str, int] = {tm: 0 for tm in target_maps}

        for rel_name, fn_idx in stripped_db.enumerate_all():
            if fn_idx >= len(fn_to_ckey_start) - 1:
                continue
            start = fn_to_ckey_start[fn_idx]
            end = fn_to_ckey_start[fn_idx + 1]
            for ci in range(start, end):
                flags = struct.unpack_from("<I", root_data, ckey_off + ci * 24)[0]
                pkg_id = flags & 0x00FFFFFF
                if pkg_id not in map_pkg_ids:
                    continue
                tm_key, _full_pkg = map_pkg_ids[pkg_id]
                ckey = root_data[ckey_off + ci * 24 + 4 : ckey_off + ci * 24 + 20]
                blob = casc.read_by_ckey(ckey)
                if blob is None:
                    continue
                # 输出文件名按标准大小写：traynor02.SC2Map 等
                map_folder_name = tm_key[:-7] + ".SC2Map"
                clean_rel = rel_name.replace("\\", "/").lstrip("/")
                dest = out_dir / map_folder_name / Path(clean_rel)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(blob)
                extracted_counts[tm_key] += 1

        print("\n[DONE] Offline CASC extraction summary:")
        for tm, cnt in sorted(extracted_counts.items()):
            print(f"       {tm[:-7]}.SC2Map -> {cnt} files")
    finally:
        casc.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract 100% vanilla SC2 campaign maps from local SC2Data")
    parser.add_argument("--sc2-root", default=r"E:\wfzw\StarCraft II")
    parser.add_argument("--out", default=str(ROOT / "raw_maps"))
    args = parser.parse_args()
    extract_vanilla_maps(Path(args.sc2_root), Path(args.out), TARGET_MAPS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
