#!/usr/bin/env python3
"""将 custom_assets/swarm 中的全部自定义资产编目、3D 渲染预览并生成可离线打开的静态展示网页。

用法（需使用带 numpy + Pillow 的 Python 3.13+）：
    C:\\Python313\\python.EXE -B tools\\build_asset_gallery.py
"""
from __future__ import annotations

import json
import math
import re
import struct
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SWARM_DIR = ROOT / "custom_assets" / "swarm"
MODEL_MOD = SWARM_DIR / "喵头嘤の奇妙战役-虫群之心-模型.SC2Mod"
DATA_MOD = SWARM_DIR / "喵头嘤の奇妙战役-虫群之心-数据.SC2Mod"
GALLERY_DIR = ROOT / "custom_assets" / "gallery"

# 常见精选模型中文名补充映射（优先于英文文件名显示）
CURATED_NAMES: dict[str, str] = {
    "storm_hero_raynor_ultimate": "风暴终极雷诺 (游骑兵指挥官)",
    "storm_hero_kerrigan_ghost": "机甲幽灵凯瑞甘 (需.m3a)",
    "storm_hero_nova_base": "风暴诺娃 (幽灵特工·需.m3a)",
    "storm_hero_nova_base_holo": "风暴诺娃 · 全息幻象",
    "storm_hero_kerrigan_ultimate": "风暴终极凯瑞甘 (刀锋女王)",
    "storm_hero_stukov_base": "风暴斯托科夫 (感染指挥官·需.m3a)",
    "storm_hero_dehaka_ultimate": "风暴德哈卡 (原始虫群领袖)",
    "storm_hero_butcher_zerg": "风暴异虫屠夫 (狂战巨兽)",
    "storm_hero_zagara_ultimate": "风暴扎加拉 (虫母)",
    "storm_morph_abathur_base_megathur": "阿巴瑟终极巨兽 (需.m3a)",
    "storm_merc_starcraft_archangel": "大天使泰坦双形态机甲",
    "unit_battlecruisergiant": "盖赫纳巨型战列巡航舰",
    "medic_blackops": "黑衣行动战斗医疗兵",
    "longshot troope": "长弓幽灵狙击兵",
    "alice": "爱丽丝 (定制二次元人形)",
    "corruptprincess": "堕落公主 (定制人形)",
    "moebius_adjutant_portrait_large": "莫比斯大型副官头像",
    "moebius_diamondback": "莫比斯响尾蛇悬浮战车",
    "moebius_hunter": "莫比斯重型猎手机甲",
    "moebius_marine": "莫比斯精锐陆战队员",
    "moebius_siegetank": "莫比斯强袭攻城坦克",
    "moebius_siegetank_sieged": "莫比斯攻城坦克 (架起)",
    "moebius_vessel": "莫比斯科学球",
    "moebius_widowmine": "莫比斯寡妇雷",
    "unit_royal_warhound": "克哈皇家战犬机甲",
    "unit_royal_firebat": "克哈皇家重装火蝠",
    "unit_royal_banshee": "克哈皇家女妖战机",
    "siegetank_mengsk_coop_sieged_new": "蒙斯克皇家坦克 (架起新版)",
    "umojan_crab": "尤摩扬战蟹重机甲",
    "umojan_gorka": "尤摩扬突袭机甲",
    "umojan_heavy": "尤摩扬重型作战机器人",
    "valkyrie_junker_collection": "废土女武神护卫舰",
    "wraith_umojan_collection": "尤摩扬幽灵战机",
    "griffon_junker_collection": "废土狮鹫运兵艇",
    "f1": "自定义单位 F1 (泰伦重甲步兵)",
    "p10": "自定义单位 P10 (重装机甲兵)",
    "dark moon": "暗月风暴战舰 (塔达林)",
    "taldarim_nightshade": "塔达林夜影追猎者",
    "protossfrigate_taldarim": "塔达林护卫舰",
    "unit_behemothadvanced_experimented": "实验型强化混元体巨兽",
    "01uzm_fortressroach": "堡垒蟑螂 (异虫重装)",
    "aberration_new": "新版畸变体",
    "ravager_corpser": "爆裂破坏者 (异虫)",
    "swarmhost_creeper_new": "爬行虫群宿主 (新版)",
    "leviathan_webby_collection": "织网利维坦巨兽",
    "storm_pet_kerriganzergling_base": "风暴强化跳虫",
    "storm_pet_zagarahydralisk_base_v09": "风暴强化刺蛇",
    "storm_pet_zagararoach_base": "风暴强化蟑螂",
    "unit_smallfighters_1": "小型拦截战机 1 型",
    "unit_smallfighters_2": "小型拦截战机 2 型",
    "unit_smallfighters_3": "小型拦截战机 3 型",
    "odin_attach_xanthos_main": "萨索斯巨兽核心模块",
    "odin_attach_xanthos_arm_flame": "萨索斯巨兽火焰臂",
    "odin_attach_xanthos_arm_railgun": "萨索斯巨兽磁轨炮臂",
    "odin_attach_xanthos_leg_left": "萨索斯巨兽左腿",
    "odin_attach_xanthos_leg_right": "萨索斯巨兽右腿",
}


class CascBridge:
    """按需从本地星际争霸 II CASC 读取缺失的原生 .dds 贴图与路径清单。"""

    def __init__(self) -> None:
        self.paths: set[str] = set()
        self._casc = None
        self._rd: bytes = b""
        self._ck_off = 0
        self._fn_to_ck: list[int] = []
        self._path_to_idx: dict[str, int] = {}
        self._init()

    def _init(self) -> None:
        try:
            sys.path.insert(0, str(ROOT / "launcher" / "server"))
            sys.path.insert(0, str(ROOT / "tools"))
            import extract_casc_maps as ecm
            import sc2_site

            info = sc2_site.detect_sc2(ROOT)
            if not info.get("found"):
                return
            casc = ecm.LocalSC2CASC(Path(info["path"]))
            rd = casc.read_by_ckey(casc.root_ckey)
            hdr_ver = struct.unpack_from("<III", rd, 0)[1]
            pos = 12 + (8 if hdr_ver == 2 else 0)
            mi_off, _mi_cnt, _mi_sz, ck_off, ck_cnt, _fn_cnt, _ck_sz = struct.unpack_from("<7I", rd, pos)
            mis = [struct.unpack_from("<IIIII", rd, mi_off + i * 20) for i in range(3)]
            fn_to_ck = [0]
            for i in range(ck_cnt):
                if struct.unpack_from("<I", rd, ck_off + i * 24)[0] & 0x80000000:
                    fn_to_ck.append(i + 1)
            sdb = ecm.load_mar_db(rd, mis[1][3], mis[1][1])
            for rel, fidx in sdb.enumerate_all():
                norm = rel.lower().replace("\\", "/")
                self.paths.add(norm)
                self._path_to_idx[norm] = fidx
            self._casc = casc
            self._rd = rd
            self._ck_off = ck_off
            self._fn_to_ck = fn_to_ck
        except Exception as exc:
            print(f"[WARN] 本地 CASC 未初始化（仅检查包内贴图）: {exc}")

    def read_bytes(self, rel_path: str) -> bytes | None:
        if not self._casc:
            return None
        norm = rel_path.lower().replace("\\", "/").lstrip("/")
        fidx = self._path_to_idx.get(norm)
        if fidx is None or fidx >= len(self._fn_to_ck) - 1:
            return None
        for ci in range(self._fn_to_ck[fidx], self._fn_to_ck[fidx + 1]):
            blob = self._casc.read_by_ckey(self._rd[self._ck_off + ci * 24 + 4 : self._ck_off + ci * 24 + 20])
            if blob:
                return blob
        return None

    def close(self) -> None:
        if self._casc:
            try:
                self._casc.close()
            except Exception:
                pass


# ----------------------------------------------------------------------
# MD34 (.m3) 网格与材质解析 + Numpy 向量化 3D 渲染器
# ----------------------------------------------------------------------
class M3Mesh:
    __slots__ = ("verts", "uvs", "faces", "face_tex", "all_dds", "primary_dds")

    def __init__(
        self,
        verts: np.ndarray,
        uvs: np.ndarray,
        faces: np.ndarray,
        face_tex: list[str],
        all_dds: list[str],
        primary_dds: str,
    ) -> None:
        self.verts = verts          # (N, 3) float32
        self.uvs = uvs              # (N, 2) float32
        self.faces = faces          # (M, 3) int32
        self.face_tex = face_tex    # len M (path or "")
        self.all_dds = all_dds
        self.primary_dds = primary_dds


def _pick_best_fx_dds(dds_list: list[str]) -> str:
    if not dds_list:
        return ""
    bad = ("_norm", "_normal", "_spec", "_specular", "_gloss", "_mask", "noise", "displacement", "splat", "decal")
    preferred = [d for d in dds_list if not any(b in d.lower() for b in bad)]
    pool = preferred or dds_list
    for d in pool:
        dl = d.lower()
        if "_diff" in dl or "diffuse" in dl or "_emis" in dl:
            return d
    return pool[0]


def parse_m3(path: Path) -> M3Mesh:
    raw = path.read_bytes()
    all_dds = sorted(
        set(
            m.decode("ascii", errors="ignore").replace("\\", "/").lstrip("/")
            for m in re.findall(rb"[A-Za-z0-9_\\/\-\. ]+\.dds", raw, re.I)
        )
    )
    if len(raw) < 16 or raw[:4] != b"43DM":
        return M3Mesh(np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    _, idx_off, idx_cnt = struct.unpack_from("<4sII", raw, 0)
    entries: list[tuple[str, int, int, int]] = []
    for i in range(idx_cnt):
        tag_raw, off, cnt, ver = struct.unpack_from("<4sIII", raw, idx_off + i * 16)
        entries.append((tag_raw[::-1].decode("ascii", errors="replace"), off, cnt, ver))

    by_tag: dict[str, list[tuple[int, str, int, int, int]]] = {}
    for i, e in enumerate(entries):
        by_tag.setdefault(e[0], []).append((i, *e))

    def read_str(idx: int) -> str:
        if idx <= 0 or idx >= len(entries):
            return ""
        t, o, c, _ = entries[idx]
        if t != "CHAR" or c <= 0 or o + c > len(raw):
            return ""
        return raw[o : o + c].rstrip(b"\x00").decode("utf-8", errors="replace").replace("\\", "/").lstrip("/")

    if "MODL" not in by_tag or "DIV_" not in by_tag:
        return M3Mesh(np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    modl_off = by_tag["MODL"][0][2]
    div_idx = by_tag["DIV_"][0][0]
    div_off = by_tag["DIV_"][0][2]

    vflags = v_cnt = 0
    v_idx = -1
    for off in range(0, min(420, len(raw) - modl_off), 4):
        c, ref = struct.unpack_from("<II", raw, modl_off + off)
        if ref == div_idx and c == 1 and off >= 16:
            vflags, v_cnt, v_idx = struct.unpack_from("<III", raw, modl_off + off - 16)
            break

    if v_idx <= 0 or v_idx >= len(entries) or v_cnt == 0:
        return M3Mesh(np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    f_cnt, f_idx, _ = struct.unpack_from("<III", raw, div_off)
    r_cnt, r_idx, _ = struct.unpack_from("<III", raw, div_off + 12)
    if f_cnt < 3 or r_cnt == 0 or f_idx >= len(entries) or r_idx >= len(entries):
        return M3Mesh(np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    r_tag, r_off, r_num, r_ver = entries[r_idx]
    if r_tag != "REGN" or r_num == 0:
        return M3Mesh(np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    r_st = 36 if r_ver == 3 else (40 if r_ver == 4 else 48)
    regions: list[tuple[int, int, int, int]] = []
    tot_v = 0
    for ri in range(r_num):
        ro = r_off + ri * r_st
        if ro + 24 > len(raw):
            break
        fv, nv, ff, nf = struct.unpack_from("<4I", raw, ro + 8)
        regions.append((fv, nv, ff, nf))
        tot_v = max(tot_v, fv + nv)

    if tot_v <= 0:
        return M3Mesh(np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    vstride = v_cnt // tot_v
    if vstride < 24 or (v_cnt - tot_v * vstride) >= 16:
        # Fallback compute from flags
        vstride = 24
        if vflags & 0x200:
            vstride += 4
        uv_cnt = sum(1 for b in (0x20000, 0x40000, 0x80000, 0x100000) if vflags & b)
        vstride += max(1, uv_cnt) * 4 + 4
        tot_v = min(tot_v, v_cnt // vstride)
    if vstride < 28 or tot_v <= 0:
        return M3Mesh(np.zeros((0, 3), np.float32), np.zeros((0, 2), np.float32), np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    v_off = entries[v_idx][1]
    buf = np.frombuffer(raw, dtype=np.uint8, count=tot_v * vstride, offset=v_off).reshape(tot_v, vstride)
    verts = np.ascontiguousarray(buf[:, :12]).view(np.float32).reshape(tot_v, 3).copy()

    uv_off = 28 if (vflags & 0x200) else 24
    if uv_off + 4 <= vstride:
        uv_i16 = np.ascontiguousarray(buf[:, uv_off : uv_off + 4]).view(np.int16).reshape(tot_v, 2)
        uvs = uv_i16.astype(np.float32) / 2048.0
    else:
        uvs = np.zeros((tot_v, 2), np.float32)

    # 材质映射: regionIdx -> MATM -> MAT_ -> LAYR diffuse .dds
    reg_tex: dict[int, str] = {}
    if "BAT_" in by_tag and "MATM" in by_tag and "MAT_" in by_tag:
        bat_i, _, bat_o, bat_c, bat_v = by_tag["BAT_"][0]
        bat_st = 14 if bat_v <= 1 else 16
        matm_i, _, matm_o, matm_c, _ = by_tag["MATM"][0]
        matm_nxt = entries[matm_i + 1][1] if matm_i + 1 < len(entries) else idx_off
        matm_st = (matm_nxt - matm_o) // max(1, matm_c)
        mat_i, _, mat_o, mat_c, _ = by_tag["MAT_"][0]
        mat_nxt = entries[mat_i + 1][1] if mat_i + 1 < len(entries) else idx_off
        mat_st = (mat_nxt - mat_o) // max(1, mat_c)

        mat_diffuse_cache: dict[int, str] = {}
        for bi in range(bat_c):
            bo = bat_o + bi * bat_st
            if bo + 12 > len(raw):
                break
            reg_id = struct.unpack_from("<H", raw, bo + 4)[0]
            matm_id = struct.unpack_from("<H", raw, bo + 10)[0]
            if matm_id >= matm_c or reg_id in reg_tex:
                continue
            mtype, midx = struct.unpack_from("<II", raw, matm_o + matm_id * matm_st)
            if mtype != 1 or midx >= mat_c:
                continue
            if midx not in mat_diffuse_cache:
                mo = mat_o + midx * mat_st
                chosen = ""
                for loff in (52, 64, 40, 76):
                    if loff + 8 <= mat_st:
                        lc, lref = struct.unpack_from("<II", raw, mo + loff)
                        if lc == 1 and 0 < lref < len(entries) and entries[lref][0] == "LAYR":
                            lo = entries[lref][1]
                            if lo + 12 <= len(raw):
                                _, sidx = struct.unpack_from("<II", raw, lo + 4)
                                s = read_str(sidx)
                                if s.lower().endswith(".dds"):
                                    chosen = s
                                    break
                mat_diffuse_cache[midx] = chosen
            if mat_diffuse_cache[midx]:
                reg_tex[reg_id] = mat_diffuse_cache[midx]

    f_off = entries[f_idx][1]
    all_idx = np.frombuffer(raw, dtype=np.uint16, count=f_cnt, offset=f_off)
    face_chunks: list[np.ndarray] = []
    face_tex: list[str] = []
    for r_id, (fv, nv, ff, nf) in enumerate(regions):
        if nf < 3 or ff + nf > f_cnt:
            continue
        sub = all_idx[ff : ff + nf].reshape(-1, 3).astype(np.int32) + fv
        valid = (sub[:, 0] < tot_v) & (sub[:, 1] < tot_v) & (sub[:, 2] < tot_v)
        sub = sub[valid]
        if len(sub) == 0:
            continue
        face_chunks.append(sub)
        tex = reg_tex.get(r_id, "")
        face_tex.extend([tex] * len(sub))

    if not face_chunks:
        return M3Mesh(verts, uvs, np.zeros((0, 3), np.int32), [], all_dds, _pick_best_fx_dds(all_dds))

    faces = np.vstack(face_chunks)
    # 过滤掉纯透明/粒子或体积过大的异常面片的备用主贴图
    p_dds = ""
    for tex in face_tex:
        if tex and not any(k in tex.lower() for k in ("smoke", "glow", "decal", "noise", "fire")):
            p_dds = tex
            break
    if not p_dds:
        p_dds = _pick_best_fx_dds(all_dds)
    # 若部分子网格未命中材质层，回退使用主漫反射贴图，避免出现灰白素模板块
    if p_dds:
        face_tex = [t or p_dds for t in face_tex]
    return M3Mesh(verts, uvs, faces, face_tex, all_dds, p_dds)


class TextureLoader:
    def __init__(self, casc: CascBridge) -> None:
        self.casc = casc
        self._cache: dict[str, np.ndarray | None] = {}
        self._mod_files: dict[str, Path] = {}
        for p in MODEL_MOD.rglob("*"):
            if p.is_file():
                self._mod_files[p.relative_to(MODEL_MOD).as_posix().lower()] = p

    def has_in_mod(self, rel: str) -> bool:
        return rel.lower().replace("\\", "/").lstrip("/") in self._mod_files

    def load_rgba_array(self, rel: str, max_dim: int = 256) -> np.ndarray | None:
        if not rel:
            return None
        key = rel.lower().replace("\\", "/").lstrip("/")
        if key in self._cache:
            return self._cache[key]
        im = self.open_pil(key)
        if im is None:
            self._cache[key] = None
            return None
        if max(im.size) > max_dim:
            im.thumbnail((max_dim, max_dim), Image.Resampling.BILINEAR)
        arr = np.array(im.convert("RGBA"), dtype=np.uint8)
        self._cache[key] = arr
        return arr

    def open_pil(self, rel: str) -> Image.Image | None:
        key = rel.lower().replace("\\", "/").lstrip("/")
        p = self._mod_files.get(key)
        if p is not None:
            try:
                return Image.open(p).convert("RGBA")
            except Exception:
                return None
        blob = self.casc.read_bytes(key)
        if blob:
            import io
            try:
                return Image.open(io.BytesIO(blob)).convert("RGBA")
            except Exception:
                return None
        return None


def _make_backdrop(size: int, accent_rgb: tuple[int, int, int] = (56, 189, 248)) -> Image.Image:
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    cx, cy = size * 0.5, size * 0.54
    dist = np.sqrt(((x - cx) / (size * 0.55)) ** 2 + ((y - cy) / (size * 0.55)) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 2.2
    bg = np.zeros((size, size, 4), dtype=np.uint8)
    bg[..., 0] = np.clip(11 + glow * accent_rgb[0] * 0.22, 0, 255).astype(np.uint8)
    bg[..., 1] = np.clip(18 + glow * accent_rgb[1] * 0.22, 0, 255).astype(np.uint8)
    bg[..., 2] = np.clip(30 + glow * accent_rgb[2] * 0.25, 0, 255).astype(np.uint8)
    bg[..., 3] = 255
    return Image.fromarray(bg, mode="RGBA")


def render_mesh_preview(
    mesh: M3Mesh,
    tex_loader: TextureLoader,
    out_path: Path,
    azimuth_deg: float = 38.0,
    elev_deg: float = 22.0,
    final_size: int = 320,
    accent_rgb: tuple[int, int, int] = (56, 189, 248),
) -> bool:
    if len(mesh.faces) == 0 or len(mesh.verts) < 3:
        return False

    verts = mesh.verts
    finite_mask = np.isfinite(verts).all(axis=1)
    if not finite_mask.any():
        return False

    # 使用 2%~98% 分位数确定居中与缩放，避免单个离散粒子/锚点把主体缩得过小
    valid_v = verts[finite_mask]
    lo = np.percentile(valid_v, 2.0, axis=0)
    hi = np.percentile(valid_v, 98.0, axis=0)
    span = float(np.linalg.norm(hi - lo))
    if span < 1e-4:
        lo = valid_v.min(axis=0)
        hi = valid_v.max(axis=0)
        span = float(np.linalg.norm(hi - lo))
    if span < 1e-4:
        return False

    center = (lo + hi) * 0.5
    v_norm = (verts - center) / (span * 0.58)

    # 相机旋转：SC2 世界坐标系为 +Z 朝上，+Y/+X 为水平面
    az = math.radians(azimuth_deg)
    el = math.radians(elev_deg)
    # 先绕 Z 轴旋转 azimuth，再绕屏幕 X 轴俯仰 elevation
    ca, sa = math.cos(az), math.sin(az)
    ce, se = math.cos(el), math.sin(el)

    x1 = v_norm[:, 0] * ca - v_norm[:, 1] * sa
    y1 = v_norm[:, 0] * sa + v_norm[:, 1] * ca
    z1 = v_norm[:, 2]

    # 视图坐标：vx 向右，vy 向上(+Z为主)，vz 朝向观察者(越大越近)
    vx = x1
    vy = z1 * ce - y1 * se
    vz = y1 * ce + z1 * se

    # 若三角面过多(>28000)先剔除退化/全超界面，加快绘制
    faces = mesh.faces
    v0 = vx[faces[:, 0]], vy[faces[:, 0]], vz[faces[:, 0]]
    v1 = vx[faces[:, 1]], vy[faces[:, 1]], vz[faces[:, 1]]
    v2 = vx[faces[:, 2]], vy[faces[:, 2]], vz[faces[:, 2]]

    # 视图空间法线
    e1x, e1y, e1z = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
    e2x, e2y, e2z = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
    nx = e1y * e2z - e1z * e2y
    ny = e1z * e2x - e1x * e2z
    nz = e1x * e2y - e1y * e2x
    nlen = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    nx /= nlen
    ny /= nlen
    nz /= nlen

    # 三点光照（主光前右上 + 冷补光左 + 边缘轮廓光）
    l1 = np.array([0.48, 0.72, 0.50], dtype=np.float32)
    l1 /= np.linalg.norm(l1)
    l2 = np.array([-0.65, 0.25, 0.45], dtype=np.float32)
    l2 /= np.linalg.norm(l2)
    # 兼容双面薄片模型：使用 abs(ndotl)
    d1 = np.abs(nx * l1[0] + ny * l1[1] + nz * l1[2])
    d2 = np.abs(nx * l2[0] + ny * l2[1] + nz * l2[2])
    rim = (1.0 - np.abs(nz)) ** 2.2
    shade = np.clip(0.32 + 0.68 * d1 + 0.22 * d2 + 0.20 * rim, 0.25, 1.35)

    # 采样贴图主色（按三角面中心 UV 采样对应材质漫反射贴图）
    uv0 = mesh.uvs[faces[:, 0]]
    uv1 = mesh.uvs[faces[:, 1]]
    uv2 = mesh.uvs[faces[:, 2]]
    uvc = (uv0 + uv1 + uv2) / 3.0
    u_wrapped = np.mod(uvc[:, 0], 1.0)
    v_wrapped = np.mod(uvc[:, 1], 1.0)

    m_cnt = len(faces)
    base_colors = np.full((m_cnt, 4), [158, 178, 205, 255], dtype=np.float32)

    # 按材质贴图分组向量化查色
    tex_groups: dict[str, list[int]] = {}
    for fi, tpath in enumerate(mesh.face_tex):
        if tpath:
            tex_groups.setdefault(tpath, []).append(fi)
    for tpath, idxs in tex_groups.items():
        arr = tex_loader.load_rgba_array(tpath, max_dim=256)
        if arr is None:
            continue
        th, tw, _ = arr.shape
        ia = np.array(idxs, dtype=np.int32)
        px = np.clip((u_wrapped[ia] * (tw - 1)).astype(np.int32), 0, tw - 1)
        py = np.clip((v_wrapped[ia] * (th - 1)).astype(np.int32), 0, th - 1)
        sampled = arr[py, px].astype(np.float32)
        base_colors[ia] = sampled

    # 跳过纯透明粒子面（alpha < 25）及超大包围盒粒子片
    keep = base_colors[:, 3] >= 25.0
    if not keep.any():
        keep = np.ones(m_cnt, dtype=bool)
        base_colors[:, 3] = 255.0

    # 屏幕投影 (2x 超采样画布)
    ss = final_size * 2
    # 取 2%~98% 投影包络自适应缩放，保证画面饱满居中
    sx_all = vx * (ss * 0.42) + ss * 0.5
    sy_all = -vy * (ss * 0.42) + ss * 0.52

    # 画家算法按三角面平均深度由远到近排序
    z_mean = (v0[2] + v1[2] + v2[2]) / 3.0
    order = np.argsort(z_mean[keep])
    kept_idx = np.nonzero(keep)[0][order]

    img = _make_backdrop(ss, accent_rgb)
    draw = ImageDraw.Draw(img, "RGBA")

    rgb_shaded = np.clip(base_colors[:, :3] * shade[:, None], 0, 255).astype(np.uint8)
    alpha_u8 = np.clip(base_colors[:, 3], 0, 255).astype(np.uint8)

    # 若三角面超多(>35000)，适度抽稀以免单模过慢
    step = 2 if len(kept_idx) > 45000 else 1
    if step > 1:
        kept_idx = kept_idx[::step]

    f_arr = faces[kept_idx]
    x0 = sx_all[f_arr[:, 0]].tolist()
    y0 = sy_all[f_arr[:, 0]].tolist()
    x1p = sx_all[f_arr[:, 1]].tolist()
    y1p = sy_all[f_arr[:, 1]].tolist()
    x2 = sx_all[f_arr[:, 2]].tolist()
    y2 = sy_all[f_arr[:, 2]].tolist()
    cols = rgb_shaded[kept_idx].tolist()
    als = alpha_u8[kept_idx].tolist()

    poly = draw.polygon
    for k in range(len(kept_idx)):
        c = cols[k]
        poly([(x0[k], y0[k]), (x1p[k], y1p[k]), (x2[k], y2[k])], fill=(c[0], c[1], c[2], als[k]))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((final_size, final_size), Image.Resampling.LANCZOS).save(out_path, format="PNG", optimize=True)
    return True


def render_fx_fallback_preview(
    primary_dds: str,
    tex_loader: TextureLoader,
    out_path: Path,
    size: int = 200,
    is_fx: bool = True,
) -> str:
    """当特效模型仅含粒子发射器（0 三角面）时，渲染其主特效贴图作为预览。"""
    img = _make_backdrop(size, (192, 132, 252) if is_fx else (56, 189, 248))
    if primary_dds:
        pil = tex_loader.open_pil(primary_dds)
        if pil is not None:
            pad = int(size * 0.12)
            pil.thumbnail((size - pad * 2, size - pad * 2), Image.Resampling.LANCZOS)
            px = (size - pil.width) // 2
            py = (size - pil.height) // 2
            img.alpha_composite(pil, (px, py))
            out_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(out_path, format="PNG", optimize=True)
            return "texture"

    # 若既无网格也无可解码贴图，绘制清晰的矢量徽记占位
    draw = ImageDraw.Draw(img, "RGBA")
    c = size // 2
    r = int(size * 0.24)
    draw.ellipse((c - r, c - r, c + r, c + r), outline=(148, 163, 184, 180), width=3)
    draw.line((c - r, c, c + r, c), fill=(56, 189, 248, 160), width=2)
    draw.line((c, c - r, c, c + r), fill=(56, 189, 248, 160), width=2)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG", optimize=True)
    return "placeholder"


# ----------------------------------------------------------------------
# XML / 本地化字符串关联与分类
# ----------------------------------------------------------------------
def load_mod_metadata() -> tuple[dict[str, str], dict[str, list[str]], dict[str, list[str]], dict[str, list[str]], dict[str, str]]:
    strings: dict[str, str] = {}
    for m in (DATA_MOD, MODEL_MOD):
        for gs in m.rglob("GameStrings.txt"):
            for line in gs.read_text(encoding="utf-8", errors="replace").splitlines():
                if "=" in line:
                    k, v = line.split("=", 1)
                    strings[k.strip()] = v.strip()

    m3_to_models: dict[str, list[str]] = {}
    model_to_m3a: dict[str, list[str]] = {}
    for m in (DATA_MOD, MODEL_MOD):
        for xf in m.rglob("ModelData.xml"):
            try:
                root = ET.parse(xf).getroot()
            except Exception:
                continue
            for cm in root.findall("CModel"):
                mid = cm.attrib.get("id", "")
                mel = cm.find("Model")
                if mel is not None and mel.attrib.get("value"):
                    val = mel.attrib["value"].replace("\\", "/").lstrip("/").lower()
                    m3_to_models.setdefault(val, []).append(mid)
                m3as = [ra.attrib.get("value", "").replace("\\", "/").lstrip("/") for ra in cm.findall("RequiredAnims") if ra.attrib.get("value")]
                if m3as and mid:
                    model_to_m3a[mid] = m3as

    model_to_units: dict[str, list[str]] = {}
    unit_to_icon: dict[str, str] = {}
    for m in (DATA_MOD, MODEL_MOD):
        for xf in m.rglob("ActorData.xml"):
            try:
                root = ET.parse(xf).getroot()
            except Exception:
                continue
            for act in root.findall("CActorUnit"):
                uname = act.attrib.get("unitName") or act.attrib.get("id", "")
                mel = act.find("Model")
                if mel is not None and mel.attrib.get("value") and uname:
                    model_to_units.setdefault(mel.attrib["value"], []).append(uname)
                ic = act.find("UnitIcon")
                if ic is not None and ic.attrib.get("value") and uname:
                    unit_to_icon[uname] = ic.attrib["value"].replace("\\", "/").lstrip("/")

    return strings, m3_to_models, model_to_m3a, model_to_units, unit_to_icon


def classify_faction(category: str, stem_l: str, rel_l: str) -> str:
    if category == "buildings":
        return "建筑"
    if category == "effects":
        return "特效"
    if any(k in stem_l for k in ("storm_hero_raynor", "storm_hero_kerrigan_ghost", "storm_hero_nova", "longshot")):
        return "泰伦英雄"
    if "moebius" in stem_l:
        return "莫比斯军团"
    if "royal" in stem_l or "mengsk" in stem_l:
        return "皇家卫队"
    if any(k in stem_l for k in ("umojan", "junker", "archangel", "blackops", "battlecruisergiant", "smallfighters", "odin_attach")):
        return "尤摩扬/佣兵"
    if any(k in stem_l for k in ("alice", "corruptprincess", "f1", "p10")):
        return "定制/特殊角色"
    if any(k in stem_l for k in ("taldarim", "dark moon", "protoss")):
        return "星灵/塔达林"
    return "虫群"


def is_variant_model(stem_l: str) -> bool:
    suffixes = ("_death", "_death_v09", "_deathragdoll", "_placement", "_portrait", "_portrait_large", "_birth", "_egg", "_cocoon", "_anim")
    if any(stem_l.endswith(s) or s in stem_l for s in suffixes):
        return True
    if stem_l.startswith(("odin_attach_", "unit_tentacle")):
        return True
    return False


def pretty_cn_name(stem: str, units: list[str], strings: dict[str, str]) -> str:
    key = stem.strip().lower()
    if key in CURATED_NAMES:
        return CURATED_NAMES[key]
    for u in units:
        zn = strings.get(f"Unit/Name/{u}", "")
        if zn:
            return zn
    return stem.strip().replace("_", " ")


# ----------------------------------------------------------------------
# 生成静态 HTML / CSS / JS 展示页
# ----------------------------------------------------------------------
INDEX_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>《精锐纪元》自定义模型与资产选型画廊</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <header class="topbar">
    <div class="brand">
      <div class="brand-badge">EE</div>
      <div>
        <h1>《精锐纪元》自定义资产选型画廊</h1>
        <p id="subtitleStats" class="sub">正在加载资产索引...</p>
      </div>
    </div>
    <div class="topbar-actions">
      <input id="searchInput" type="search" placeholder="搜索编号 (#U048)、中文名、文件名、阵营..." />
      <button id="btnOpenSelectedTab" class="btn-accent" type="button">⭐ 已选方案 (<span id="selectedCountBadge">0</span>)</button>
    </div>
  </header>

  <nav class="tabs" id="categoryTabs">
    <button class="tab active" data-cat="units" type="button">单位与英雄 <span class="cnt" id="cntUnits">0</span></button>
    <button class="tab" data-cat="buildings" type="button">建筑设施 <span class="cnt" id="cntBuildings">0</span></button>
    <button class="tab" data-cat="effects" type="button">特效与投射物 <span class="cnt" id="cntEffects">0</span></button>
    <button class="tab" data-cat="icons" type="button">按钮图标 <span class="cnt" id="cntIcons">0</span></button>
    <button class="tab" data-cat="selected" type="button">⭐ 我的选型设计单 <span class="cnt" id="cntSelected">0</span></button>
  </nav>

  <section class="toolbar" id="filterToolbar">
    <div class="faction-pills" id="factionPills"></div>
    <div class="toggles">
      <label class="chk"><input type="checkbox" id="chkHideVariants" checked /> 隐藏死亡/蛋/附属零件变体</label>
      <label class="chk"><input type="checkbox" id="chkOnlyReady" /> 仅显示贴图 100% 闭环</label>
      <span id="visibleCountLabel" class="vis-label"></span>
    </div>
  </section>

  <main id="mainContainer" class="grid-wrap"></main>

  <dialog id="detailModal" class="modal">
    <div class="modal-card">
      <div class="modal-head">
        <div>
          <span id="mCode" class="code-pill">#U001</span>
          <h2 id="mTitle">模型名称</h2>
          <span id="mFile" class="mono muted"></span>
        </div>
        <button id="mClose" class="btn-ghost" type="button">✕ 关闭</button>
      </div>
      <div class="modal-body">
        <div class="modal-views">
          <div class="view-box">
            <img id="mPreviewMain" alt="主视角" />
            <span>正面 3/4 等距视图</span>
          </div>
          <div class="view-box" id="mAltBox">
            <img id="mPreviewAlt" alt="背面视角" />
            <span>背面 / 侧面视图</span>
          </div>
          <div class="view-box" id="mTexBox">
            <img id="mPreviewTex" alt="主漫反射贴图" />
            <span>主漫反射贴图 (.dds)</span>
          </div>
        </div>
        <div class="modal-info">
          <div class="meta-grid" id="mMetaGrid"></div>
          <div class="pick-row">
            <span class="label">选型定位：</span>
            <button class="pick-btn" data-role="hero" type="button">★ 远征英雄候选</button>
            <button class="pick-btn" data-role="elite" type="button">🛡 皇家精锐候选</button>
            <button class="pick-btn" data-role="fx" type="button">✨ 技能/特效候选</button>
            <button class="pick-btn danger" data-role="" type="button">取消选中</button>
          </div>
          <div class="notes-box">
            <label for="mNotes">设计备注（目标兵种/技能设想/缩放与动画备注，自动保存在本地浏览器）：</label>
            <textarea id="mNotes" rows="3" placeholder="例如：替换「克哈远征指挥官」主模型，T 技能改为双枪齐射激光..."></textarea>
          </div>
          <div class="tex-section">
            <div class="tex-head">
              <span>引用贴图清单（绿色=包内已有，蓝色=SC2 原生 CASC 已有，红色=缺失）</span>
              <button id="mCopyPath" class="btn-small" type="button">复制编号与路径</button>
            </div>
            <div id="mTexList" class="tex-list"></div>
          </div>
        </div>
      </div>
    </div>
  </dialog>

  <div id="toast" class="toast hidden"></div>
  <script src="data.js"></script>
  <script src="app.js"></script>
</body>
</html>
"""

STYLES_CSS = r"""
:root {
  --bg: #080d16;
  --panel: #0f1726;
  --card: #131e31;
  --border: #23334d;
  --text: #e2e8f0;
  --muted: #94a3b8;
  --accent: #38bdf8;
  --gold: #facc15;
  --green: #34d399;
  --red: #f87171;
  --purple: #c084fc;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Segoe UI", "Microsoft YaHei", system-ui, sans-serif;
  background: var(--bg);
  color: var(--text);
}
.mono { font-family: Consolas, "Courier New", monospace; }
.muted { color: var(--muted); font-size: 12px; }
.topbar {
  position: sticky; top: 0; z-index: 30;
  display: flex; justify-content: space-between; align-items: center; gap: 16px;
  padding: 14px 24px;
  background: rgba(8, 13, 22, 0.94);
  backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--border);
}
.brand { display: flex; align-items: center; gap: 12px; }
.brand-badge {
  width: 40px; height: 40px; border-radius: 10px;
  display: grid; place-items: center;
  background: linear-gradient(135deg, #0284c7, #38bdf8);
  font-weight: 800; color: #04101d; letter-spacing: 1px;
}
.brand h1 { margin: 0; font-size: 18px; }
.brand .sub { margin: 2px 0 0; font-size: 12px; color: var(--muted); }
.topbar-actions { display: flex; align-items: center; gap: 10px; }
#searchInput {
  width: 310px; padding: 8px 12px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--panel); color: var(--text);
  outline: none;
}
#searchInput:focus { border-color: var(--accent); }
.btn-accent, .btn-small, .btn-ghost {
  border: 1px solid var(--border); border-radius: 8px; cursor: pointer;
  padding: 8px 14px; font-weight: 600; color: var(--text); background: var(--panel);
}
.btn-accent { background: linear-gradient(135deg, #0369a1, #0284c7); border-color: #38bdf8; }
.btn-small { padding: 5px 10px; font-size: 12px; }
.btn-ghost:hover, .btn-small:hover { border-color: var(--accent); }
.tabs {
  display: flex; gap: 8px; padding: 12px 24px 0;
  border-bottom: 1px solid var(--border); background: var(--panel);
  flex-wrap: wrap;
}
.tab {
  border: 1px solid transparent; border-bottom: none;
  background: transparent; color: var(--muted);
  padding: 10px 16px; border-radius: 8px 8px 0 0; cursor: pointer; font-weight: 600;
}
.tab.active {
  background: var(--bg); color: var(--accent); border-color: var(--border);
}
.tab .cnt {
  margin-left: 6px; padding: 1px 7px; border-radius: 999px;
  background: #1e293b; color: #cbd5e1; font-size: 11px;
}
.toolbar {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  padding: 12px 24px; background: rgba(15, 23, 38, 0.55); border-bottom: 1px solid var(--border);
  flex-wrap: wrap;
}
.faction-pills { display: flex; gap: 6px; flex-wrap: wrap; }
.pill {
  padding: 5px 12px; border-radius: 999px; font-size: 12px; cursor: pointer;
  border: 1px solid var(--border); background: var(--panel); color: var(--muted);
}
.pill.active { background: #0c4a6e; color: #e0f2fe; border-color: var(--accent); }
.toggles { display: flex; align-items: center; gap: 16px; font-size: 13px; color: var(--muted); }
.chk { display: flex; align-items: center; gap: 6px; cursor: pointer; }
.vis-label { color: var(--gold); font-weight: 600; }

.grid-wrap {
  padding: 20px 24px 48px;
  display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 16px;
}
.grid-wrap.icons-grid {
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px;
}
.grid-wrap.selected-wrap {
  display: block; max-width: 1160px; margin: 0 auto;
}
.card {
  background: var(--card); border: 1px solid var(--border); border-radius: 12px;
  overflow: hidden; display: flex; flex-direction: column;
  transition: transform .14s ease, border-color .14s ease;
}
.card:hover { transform: translateY(-2px); border-color: var(--accent); }
.card.picked-hero { border-color: var(--gold); box-shadow: 0 0 0 1px rgba(250,204,21,.35); }
.card.picked-elite { border-color: var(--accent); box-shadow: 0 0 0 1px rgba(56,189,248,.35); }
.card.picked-fx { border-color: var(--purple); box-shadow: 0 0 0 1px rgba(192,132,252,.35); }

.thumb-wrap {
  position: relative; aspect-ratio: 1 / 1; background: #080d16; cursor: pointer; overflow: hidden;
}
.thumb-wrap img { width: 100%; height: 100%; object-fit: cover; display: block; }
.code-badge {
  position: absolute; top: 8px; left: 8px;
  background: rgba(8, 13, 22, 0.88); border: 1px solid var(--accent);
  color: var(--accent); font-weight: 800; font-size: 12px;
  padding: 2px 8px; border-radius: 6px; font-family: Consolas, monospace;
}
.role-badge {
  position: absolute; top: 8px; right: 8px;
  padding: 2px 8px; border-radius: 6px; font-size: 11px; font-weight: 700;
  background: rgba(250, 204, 21, 0.92); color: #0b1120;
}
.role-badge.elite { background: rgba(56, 189, 248, 0.92); }
.role-badge.fx { background: rgba(192, 132, 252, 0.92); }
.angle-hint {
  position: absolute; bottom: 6px; right: 8px;
  font-size: 10px; color: #cbd5e1; background: rgba(8,13,22,0.75);
  padding: 2px 6px; border-radius: 4px;
}
.card-body { padding: 12px; display: flex; flex-direction: column; gap: 6px; flex: 1; }
.card-title { font-weight: 700; font-size: 14px; line-height: 1.3; cursor: pointer; }
.card-file { font-size: 11px; color: var(--muted); word-break: break-all; }
.badges { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 2px; }
.tag {
  font-size: 11px; padding: 2px 6px; border-radius: 5px;
  background: #1e293b; color: #cbd5e1;
}
.tag.ok { background: rgba(52, 211, 153, 0.14); color: var(--green); border: 1px solid rgba(52,211,153,0.3); }
.tag.warn { background: rgba(248, 113, 113, 0.14); color: var(--red); border: 1px solid rgba(248,113,113,0.3); }
.tag.m3a { background: rgba(250, 204, 21, 0.14); color: var(--gold); border: 1px solid rgba(250,204,21,0.3); }

.card-actions {
  display: flex; gap: 6px; margin-top: auto; padding-top: 8px; border-top: 1px solid rgba(35,51,77,0.6);
}
.mini-btn {
  flex: 1; padding: 5px 4px; border-radius: 6px; font-size: 11px; font-weight: 600;
  border: 1px solid var(--border); background: var(--panel); color: var(--muted); cursor: pointer;
}
.mini-btn:hover { color: var(--text); border-color: var(--accent); }
.mini-btn.active-hero { background: rgba(250,204,21,0.2); border-color: var(--gold); color: var(--gold); }
.mini-btn.active-elite { background: rgba(56,189,248,0.2); border-color: var(--accent); color: var(--accent); }
.mini-btn.active-fx { background: rgba(192,132,252,0.2); border-color: var(--purple); color: var(--purple); }

.icon-card {
  background: var(--card); border: 1px solid var(--border); border-radius: 10px;
  padding: 10px; text-align: center; cursor: pointer;
}
.icon-card:hover { border-color: var(--accent); }
.icon-card img { width: 76px; height: 76px; border-radius: 8px; border: 1px solid #334155; }
.icon-card .ic-code { font-family: Consolas, monospace; font-size: 12px; color: var(--accent); margin-top: 6px; font-weight: 700; }
.icon-card .ic-name { font-size: 11px; color: var(--muted); word-break: break-all; margin-top: 2px; }

.modal {
  border: none; padding: 0; background: transparent; max-width: 960px; width: 94vw; color: var(--text);
}
.modal::backdrop { background: rgba(2, 6, 12, 0.8); backdrop-filter: blur(4px); }
.modal-card {
  background: var(--panel); border: 1px solid var(--border); border-radius: 14px; overflow: hidden;
}
.modal-head {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 12px;
  padding: 16px 20px; border-bottom: 1px solid var(--border); background: var(--card);
}
.modal-head h2 { margin: 4px 0; font-size: 20px; }
.code-pill {
  display: inline-block; font-family: Consolas, monospace; font-weight: 800; font-size: 12px;
  padding: 2px 8px; border-radius: 6px; background: #0c4a6e; color: var(--accent);
}
.modal-body { padding: 18px 20px; display: flex; flex-direction: column; gap: 16px; max-height: 80vh; overflow-y: auto; }
.modal-views { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
.view-box {
  background: var(--bg); border: 1px solid var(--border); border-radius: 10px; padding: 8px; text-align: center;
}
.view-box img { width: 100%; max-height: 260px; object-fit: contain; border-radius: 6px; }
.view-box span { display: block; margin-top: 6px; font-size: 11px; color: var(--muted); }
.meta-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 8px; }
.meta-item { background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 8px 10px; font-size: 12px; }
.meta-item .k { color: var(--muted); display: block; font-size: 11px; }
.pick-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.pick-btn {
  padding: 7px 12px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--card); color: var(--text); cursor: pointer; font-weight: 600; font-size: 12px;
}
.pick-btn.active { border-color: var(--gold); background: rgba(250,204,21,0.18); color: var(--gold); }
.pick-btn.danger { color: var(--red); }
.notes-box label { display: block; font-size: 12px; color: var(--muted); margin-bottom: 6px; }
.notes-box textarea {
  width: 100%; background: var(--bg); color: var(--text); border: 1px solid var(--border);
  border-radius: 8px; padding: 8px 10px; font-family: inherit;
}
.tex-head { display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: var(--muted); margin-bottom: 6px; }
.tex-list { display: flex; flex-wrap: wrap; gap: 6px; max-height: 150px; overflow-y: auto; }
.tex-pill { font-family: Consolas, monospace; font-size: 11px; padding: 3px 8px; border-radius: 5px; }
.tex-pill.mod { background: rgba(52,211,153,0.14); color: var(--green); border: 1px solid rgba(52,211,153,0.3); }
.tex-pill.casc { background: rgba(56,189,248,0.14); color: var(--accent); border: 1px solid rgba(56,189,248,0.3); }
.tex-pill.miss { background: rgba(248,113,113,0.16); color: var(--red); border: 1px solid rgba(248,113,113,0.35); }

.sel-header {
  display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px;
  padding: 16px; background: var(--panel); border: 1px solid var(--border); border-radius: 12px; margin-bottom: 16px;
}
.sel-list { display: flex; flex-direction: column; gap: 10px; }
.sel-row {
  display: grid; grid-template-columns: 76px 1fr 280px 90px; gap: 14px; align-items: center;
  background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 10px 14px;
}
.sel-row img { width: 76px; height: 76px; border-radius: 8px; object-fit: cover; }
.sel-row input {
  width: 100%; padding: 6px 8px; border-radius: 6px;
  border: 1px solid var(--border); background: var(--bg); color: var(--text);
}
.toast {
  position: fixed; bottom: 20px; right: 20px; z-index: 60;
  background: #0c4a6e; border: 1px solid var(--accent); color: #f0f9ff;
  padding: 10px 16px; border-radius: 10px; font-weight: 600;
}
.hidden { display: none !important; }
"""

APP_JS = r"""
(() => {
  const DATA = window.GALLERY_DATA;
  const STORAGE_KEY = "elite_epoch_asset_picks_v1";

  const state = {
    cat: "units",
    faction: "全部",
    search: "",
    hideVariants: true,
    onlyReady: false,
    picks: loadPicks(),
    activeItem: null,
  };

  function loadPicks() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
    } catch {
      return {};
    }
  }

  function savePicks() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.picks));
    updateCounts();
  }

  function toast(msg) {
    const el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.remove("hidden");
    clearTimeout(toast._t);
    toast._t = setTimeout(() => el.classList.add("hidden"), 2200);
  }

  function esc(s) {
    return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function getPick(code) {
    return state.picks[code] || { role: "", note: "" };
  }

  function setPickRole(code, role) {
    const cur = getPick(code);
    if (!role && !cur.note) {
      delete state.picks[code];
    } else if (!role) {
      delete state.picks[code];
    } else {
      state.picks[code] = { role, note: cur.note || "" };
    }
    savePicks();
  }

  function setPickNote(code, note) {
    const cur = getPick(code);
    if (!cur.role && !note.trim()) {
      delete state.picks[code];
    } else {
      state.picks[code] = { role: cur.role || "elite", note };
    }
    savePicks();
  }

  function updateCounts() {
    const pickedCnt = Object.values(state.picks).filter(p => p && p.role).length;
    document.getElementById("selectedCountBadge").textContent = pickedCnt;
    document.getElementById("cntSelected").textContent = pickedCnt;
    document.getElementById("cntUnits").textContent = DATA.counts.units;
    document.getElementById("cntBuildings").textContent = DATA.counts.buildings;
    document.getElementById("cntEffects").textContent = DATA.counts.effects;
    document.getElementById("cntIcons").textContent = DATA.counts.icons;
    document.getElementById("subtitleStats").textContent =
      `总计 ${DATA.counts.totalModels} 个 .m3 模型（单位/英雄 ${DATA.counts.units} · 建筑 ${DATA.counts.buildings} · 特效 ${DATA.counts.effects}）+ ${DATA.counts.icons} 枚自定义图标 | 其中 ${DATA.counts.readyModels} 个模型贴图 100% 闭环`;
  }

  function renderFactionPills() {
    const box = document.getElementById("factionPills");
    const toolbar = document.getElementById("filterToolbar");
    if (state.cat === "icons" || state.cat === "selected") {
      toolbar.classList.add("hidden");
      return;
    }
    toolbar.classList.remove("hidden");
    const items = DATA.items.filter(x => x.category === state.cat);
    const factions = ["全部", ...Array.from(new Set(items.map(x => x.faction)))];
    if (!factions.includes(state.faction)) state.faction = "全部";
    box.innerHTML = factions.map(f =>
      `<button class="pill ${f === state.faction ? "active" : ""}" data-faction="${esc(f)}" type="button">${esc(f)}</button>`
    ).join("");
    box.querySelectorAll(".pill").forEach(btn => {
      btn.addEventListener("click", () => {
        state.faction = btn.dataset.faction;
        renderMain();
      });
    });
  }

  function filteredItems() {
    const q = state.search.trim().toLowerCase();
    return DATA.items.filter(x => {
      if (x.category !== state.cat) return false;
      if (state.hideVariants && x.isVariant) return false;
      if (state.onlyReady && !x.ready) return false;
      if (state.faction !== "全部" && x.faction !== state.faction) return false;
      if (q) {
        const hay = `${x.code} ${x.cnName} ${x.fileName} ${x.faction} ${x.linkedUnits.join(" ")} ${x.linkedModels.join(" ")}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  function roleLabel(role) {
    if (role === "hero") return "★ 英雄候选";
    if (role === "elite") return "🛡 精锐候选";
    if (role === "fx") return "✨ 特效候选";
    return "";
  }

  function renderMain() {
    renderFactionPills();
    const wrap = document.getElementById("mainContainer");
    wrap.className = "grid-wrap";

    if (state.cat === "icons") {
      wrap.classList.add("icons-grid");
      const q = state.search.trim().toLowerCase();
      const icons = DATA.icons.filter(ic => !q || `${ic.code} ${ic.fileName}`.toLowerCase().includes(q));
      wrap.innerHTML = icons.map(ic => `
        <div class="icon-card" data-copy="${esc(ic.code + ' ' + ic.relPath)}" title="点击复制编号与路径">
          <img src="${esc(ic.png)}" loading="lazy" alt="${esc(ic.code)}" />
          <div class="ic-code">#${esc(ic.code)}</div>
          <div class="ic-name">${esc(ic.fileName)}</div>
        </div>
      `).join("");
      wrap.querySelectorAll(".icon-card").forEach(el => {
        el.addEventListener("click", () => {
          navigator.clipboard?.writeText(el.dataset.copy);
          toast(`已复制：${el.dataset.copy}`);
        });
      });
      return;
    }

    if (state.cat === "selected") {
      wrap.classList.add("selected-wrap");
      const picked = DATA.items.filter(x => state.picks[x.code]?.role);
      wrap.innerHTML = `
        <div class="sel-header">
          <div>
            <strong>已选模型设计单（共 ${picked.length} 项）</strong>
            <div class="muted">选型与备注均保存在当前浏览器 localStorage，可一键复制 Markdown 清单发给我直接集成到 MOD。</div>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button id="btnCopyMarkdown" class="btn-accent" type="button">📋 复制 Markdown 选型单</button>
            <button id="btnDownloadJson" class="btn-small" type="button">⬇ 导出 JSON</button>
            <button id="btnClearPicks" class="btn-small" type="button" style="color:var(--red);">清空选型</button>
          </div>
        </div>
        <div class="sel-list">
          ${picked.length === 0 ? '<div class="muted" style="padding:30px;text-align:center;">暂未选择任何模型，请回到「单位与英雄 / 建筑 / 特效」标签页点击卡片底部按钮挑选！</div>' : picked.map(x => {
            const pk = getPick(x.code);
            return `
              <div class="sel-row">
                <img src="${esc(x.preview)}" alt="${esc(x.code)}" />
                <div>
                  <div><span class="code-pill">#${esc(x.code)}</span> <strong>${esc(x.cnName)}</strong> <span class="tag">${esc(roleLabel(pk.role))}</span></div>
                  <div class="mono muted" style="margin-top:4px;">${esc(x.relPath)}</div>
                </div>
                <input type="text" data-note-code="${esc(x.code)}" value="${esc(pk.note)}" placeholder="填写设计备注（如：用于英雄/哪位精锐）..." />
                <button class="btn-small" data-remove-code="${esc(x.code)}" type="button" style="color:var(--red);">移除</button>
              </div>`;
          }).join("")}
        </div>
      `;
      wrap.querySelectorAll("input[data-note-code]").forEach(inp => {
        inp.addEventListener("input", () => setPickNote(inp.dataset.noteCode, inp.value));
      });
      wrap.querySelectorAll("button[data-remove-code]").forEach(btn => {
        btn.addEventListener("click", () => { setPickRole(btn.dataset.removeCode, ""); renderMain(); });
      });
      document.getElementById("btnCopyMarkdown")?.addEventListener("click", () => {
        const md = picked.map(x => {
          const pk = getPick(x.code);
          return `- **#${x.code} ${x.cnName}** [${roleLabel(pk.role)}] (\`${x.relPath}\`)${pk.note ? " — " + pk.note : ""}`;
        }).join("\n");
        navigator.clipboard?.writeText(md || "（空）");
        toast("Markdown 选型单已复制到剪贴板！");
      });
      document.getElementById("btnDownloadJson")?.addEventListener("click", () => {
        const out = picked.map(x => ({ code: x.code, cnName: x.cnName, relPath: x.relPath, ...getPick(x.code) }));
        const blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
        const a = document.createElement("a");
        a.href = URL.createObjectURL(blob);
        a.download = "elite-epoch-model-picks.json";
        a.click();
      });
      document.getElementById("btnClearPicks")?.addEventListener("click", () => {
        state.picks = {};
        savePicks();
        renderMain();
      });
      return;
    }

    const list = filteredItems();
    document.getElementById("visibleCountLabel").textContent = `当前显示 ${list.length} 项`;
    wrap.innerHTML = list.map(x => {
      const pk = getPick(x.code);
      const cls = pk.role ? `picked-${pk.role}` : "";
      const roleB = pk.role ? `<span class="role-badge ${pk.role}">${esc(roleLabel(pk.role))}</span>` : "";
      const altHint = x.previewAlt ? `<span class="angle-hint">悬停切背面</span>` : "";
      const texTag = x.ready
        ? `<span class="tag ok">贴图闭环</span>`
        : `<span class="tag warn">缺 ${x.missingDds.length} 贴图</span>`;
      const m3aTag = x.requiredM3a.length ? `<span class="tag m3a">需 .m3a</span>` : "";
      const triTxt = x.triangles > 0 ? `${x.triangles.toLocaleString()} 面` : `特效贴图`;
      return `
        <article class="card ${cls}" data-code="${esc(x.code)}">
          <div class="thumb-wrap" data-open="${esc(x.code)}">
            <img src="${esc(x.preview)}" ${x.previewAlt ? `data-alt="${esc(x.previewAlt)}" data-main="${esc(x.preview)}"` : ""} loading="lazy" alt="${esc(x.cnName)}" />
            <span class="code-badge">#${esc(x.code)}</span>
            ${roleB}
            ${altHint}
          </div>
          <div class="card-body">
            <div class="card-title" data-open="${esc(x.code)}">${esc(x.cnName)}</div>
            <div class="card-file mono">${esc(x.fileName)}</div>
            <div class="badges">
              <span class="tag">${esc(x.faction)}</span>
              <span class="tag">${esc(triTxt)} · ${x.sizeKb}KB</span>
              ${texTag}
              ${m3aTag}
            </div>
            <div class="card-actions">
              <button class="mini-btn ${pk.role === "hero" ? "active-hero" : ""}" data-pick="${esc(x.code)}" data-role="hero" type="button">★ 英雄</button>
              <button class="mini-btn ${pk.role === "elite" ? "active-elite" : ""}" data-pick="${esc(x.code)}" data-role="elite" type="button">🛡 精锐</button>
              <button class="mini-btn ${pk.role === "fx" ? "active-fx" : ""}" data-pick="${esc(x.code)}" data-role="fx" type="button">✨ 特效</button>
            </div>
          </div>
        </article>
      `;
    }).join("");

    wrap.querySelectorAll("img[data-alt]").forEach(img => {
      img.addEventListener("mouseenter", () => { img.src = img.dataset.alt; });
      img.addEventListener("mouseleave", () => { img.src = img.dataset.main; });
    });
    wrap.querySelectorAll("[data-open]").forEach(el => {
      el.addEventListener("click", () => openModal(el.dataset.open));
    });
    wrap.querySelectorAll("button[data-pick]").forEach(btn => {
      btn.addEventListener("click", () => {
        const code = btn.dataset.pick;
        const role = btn.dataset.role;
        const cur = getPick(code).role;
        setPickRole(code, cur === role ? "" : role);
        renderMain();
      });
    });
  }

  function openModal(code) {
    const x = DATA.items.find(i => i.code === code);
    if (!x) return;
    state.activeItem = x;
    document.getElementById("mCode").textContent = `#${x.code}`;
    document.getElementById("mTitle").textContent = x.cnName;
    document.getElementById("mFile").textContent = x.relPath;
    document.getElementById("mPreviewMain").src = x.preview;

    const altBox = document.getElementById("mAltBox");
    if (x.previewAlt) {
      altBox.classList.remove("hidden");
      document.getElementById("mPreviewAlt").src = x.previewAlt;
    } else {
      altBox.classList.add("hidden");
    }

    const texBox = document.getElementById("mTexBox");
    if (x.diffusePng) {
      texBox.classList.remove("hidden");
      document.getElementById("mPreviewTex").src = x.diffusePng;
    } else {
      texBox.classList.add("hidden");
    }

    document.getElementById("mMetaGrid").innerHTML = `
      <div class="meta-item"><span class="k">阵营 / 分类</span>${esc(x.faction)}</div>
      <div class="meta-item"><span class="k">文件体积 / 几何</span>${x.sizeKb} KB · ${x.vertices.toLocaleString()} 顶点 / ${x.triangles.toLocaleString()} 面</div>
      <div class="meta-item"><span class="k">关联 XML Model/Unit</span>${esc(x.linkedModels.concat(x.linkedUnits).join(", ") || "无 XML 绑定")}</div>
      <div class="meta-item"><span class="k">所需动画 .m3a</span>${esc(x.requiredM3a.join(", ") || "无需额外 .m3a")}</div>
    `;

    const texList = document.getElementById("mTexList");
    const pills = [
      ...x.inModDds.map(d => `<span class="tex-pill mod">包内: ${esc(d)}</span>`),
      ...x.inCascDds.map(d => `<span class="tex-pill casc">CASC: ${esc(d)}</span>`),
      ...x.missingDds.map(d => `<span class="tex-pill miss">缺失: ${esc(d)}</span>`),
    ];
    texList.innerHTML = pills.join("") || '<span class="muted">无外部 .dds 引用</span>';

    const pk = getPick(x.code);
    document.getElementById("mNotes").value = pk.note || "";
    syncModalRoleButtons();
    document.getElementById("detailModal").showModal();
  }

  function syncModalRoleButtons() {
    if (!state.activeItem) return;
    const role = getPick(state.activeItem.code).role;
    document.querySelectorAll(".pick-btn[data-role]").forEach(b => {
      b.classList.toggle("active", b.dataset.role && b.dataset.role === role);
    });
  }

  // 事件绑定
  document.getElementById("categoryTabs").addEventListener("click", e => {
    const btn = e.target.closest(".tab");
    if (!btn) return;
    document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
    btn.classList.add("active");
    state.cat = btn.dataset.cat;
    renderMain();
  });
  document.getElementById("btnOpenSelectedTab").addEventListener("click", () => {
    document.querySelector('.tab[data-cat="selected"]').click();
  });
  document.getElementById("searchInput").addEventListener("input", e => {
    state.search = e.target.value;
    renderMain();
  });
  document.getElementById("chkHideVariants").addEventListener("change", e => {
    state.hideVariants = e.target.checked;
    renderMain();
  });
  document.getElementById("chkOnlyReady").addEventListener("change", e => {
    state.onlyReady = e.target.checked;
    renderMain();
  });
  document.getElementById("mClose").addEventListener("click", () => document.getElementById("detailModal").close());
  document.querySelectorAll(".pick-btn[data-role]").forEach(btn => {
    btn.addEventListener("click", () => {
      if (!state.activeItem) return;
      setPickRole(state.activeItem.code, btn.dataset.role);
      syncModalRoleButtons();
      renderMain();
    });
  });
  document.getElementById("mNotes").addEventListener("input", e => {
    if (!state.activeItem) return;
    setPickNote(state.activeItem.code, e.target.value);
  });
  document.getElementById("mCopyPath").addEventListener("click", () => {
    if (!state.activeItem) return;
    const txt = `#${state.activeItem.code} ${state.activeItem.cnName} (${state.activeItem.relPath})`;
    navigator.clipboard?.writeText(txt);
    toast(`已复制：${txt}`);
  });

  updateCounts();
  renderMain();
})();
"""


def main() -> int:
    t0 = time.time()
    if not MODEL_MOD.is_dir():
        raise FileNotFoundError(f"未找到模型目录: {MODEL_MOD}")

    GALLERY_DIR.mkdir(parents=True, exist_ok=True)
    previews_dir = GALLERY_DIR / "previews"
    textures_dir = GALLERY_DIR / "textures"
    icons_dir = GALLERY_DIR / "icons"
    previews_dir.mkdir(parents=True, exist_ok=True)
    textures_dir.mkdir(parents=True, exist_ok=True)
    icons_dir.mkdir(parents=True, exist_ok=True)

    casc = CascBridge()
    tex_loader = TextureLoader(casc)
    strings, m3_to_models, model_to_m3a, model_to_units, _ = load_mod_metadata()

    m3a_files = sorted(p.relative_to(MODEL_MOD).as_posix() for p in MODEL_MOD.rglob("*.m3a"))
    m3a_map = {Path(p).stem.lower(): p for p in m3a_files}

    items: list[dict[str, Any]] = []
    buckets = [
        ("units", "U", MODEL_MOD / "Assets" / "Units", 320, True, (56, 189, 248)),
        ("buildings", "B", MODEL_MOD / "Assets" / "Buildings", 320, True, (250, 204, 21)),
        ("effects", "E", MODEL_MOD / "Assets" / "Effects", 200, False, (192, 132, 252)),
    ]

    try:
        for cat, prefix, folder, psize, render_alt, accent in buckets:
            files = sorted(folder.rglob("*.m3"), key=lambda p: p.name.casefold())
            print(f"[INFO] 正在处理 {cat} ({len(files)} 个 .m3)...")
            for idx, m3_path in enumerate(files, 1):
                code = f"{prefix}{idx:03d}"
                rel_path = m3_path.relative_to(MODEL_MOD).as_posix()
                rel_l = rel_path.lower()
                stem = m3_path.stem
                stem_l = stem.strip().lower()

                mesh = parse_m3(m3_path)
                in_mod_dds = [d for d in mesh.all_dds if tex_loader.has_in_mod(d)]
                in_casc_dds = [d for d in mesh.all_dds if not tex_loader.has_in_mod(d) and d.lower() in casc.paths]
                missing_dds = [d for d in mesh.all_dds if not tex_loader.has_in_mod(d) and d.lower() not in casc.paths]

                main_png = previews_dir / f"{code}.png"
                alt_rel = ""
                ok = render_mesh_preview(mesh, tex_loader, main_png, azimuth_deg=218.0, elev_deg=22.0, final_size=psize, accent_rgb=accent)
                if ok:
                    render_mode = "3d"
                    if render_alt:
                        alt_png = previews_dir / f"{code}_alt.png"
                        if render_mesh_preview(mesh, tex_loader, alt_png, azimuth_deg=38.0, elev_deg=20.0, final_size=psize, accent_rgb=accent):
                            alt_rel = f"previews/{code}_alt.png"
                else:
                    render_mode = render_fx_fallback_preview(mesh.primary_dds, tex_loader, main_png, size=psize, is_fx=(cat == "effects"))

                diff_rel = ""
                if cat in ("units", "buildings") and mesh.primary_dds:
                    pil_diff = tex_loader.open_pil(mesh.primary_dds)
                    if pil_diff is not None:
                        pil_diff.thumbnail((256, 256), Image.Resampling.LANCZOS)
                        dp = textures_dir / f"{code}_diff.png"
                        pil_diff.save(dp, format="PNG", optimize=True)
                        diff_rel = f"textures/{code}_diff.png"

                linked_models = sorted(set(m3_to_models.get(rel_l, [])))
                linked_units = sorted(set(u for mid in linked_models for u in model_to_units.get(mid, [])))
                req_m3a = sorted(set(a for mid in linked_models for a in model_to_m3a.get(mid, [])))
                if not req_m3a and stem_l.startswith("storm_"):
                    # 按文件名前缀匹配对应 RequiredAnims.m3a
                    base_tok = re.sub(r"_(ultimate|base|ghost)$", "", stem_l)
                    for mk, mv in m3a_map.items():
                        if mk.startswith(stem_l) or mk.startswith(base_tok):
                            req_m3a.append(mv)
                    req_m3a = sorted(set(req_m3a))

                items.append({
                    "code": code,
                    "category": cat,
                    "cnName": pretty_cn_name(stem, linked_units, strings),
                    "fileName": m3_path.name,
                    "relPath": rel_path,
                    "faction": classify_faction(cat, stem_l, rel_l),
                    "isVariant": is_variant_model(stem_l) if cat == "units" else False,
                    "sizeKb": max(1, m3_path.stat().st_size // 1024),
                    "vertices": int(len(mesh.verts)),
                    "triangles": int(len(mesh.faces)),
                    "renderMode": render_mode,
                    "preview": f"previews/{code}.png",
                    "previewAlt": alt_rel,
                    "diffusePng": diff_rel,
                    "linkedModels": linked_models,
                    "linkedUnits": linked_units,
                    "requiredM3a": req_m3a,
                    "inModDds": in_mod_dds,
                    "inCascDds": in_casc_dds,
                    "missingDds": missing_dds,
                    "ready": len(missing_dds) == 0,
                })

        # 转换全部 93 枚按钮图标
        btn_files = sorted((MODEL_MOD / "Assets" / "Buttons").rglob("*.dds"), key=lambda p: p.name.casefold())
        icons: list[dict[str, str]] = []
        print(f"[INFO] 正在转换 {len(btn_files)} 枚按钮图标...")
        for idx, bp in enumerate(btn_files, 1):
            code = f"I{idx:03d}"
            out_ic = icons_dir / f"{code}.png"
            try:
                im = Image.open(bp).convert("RGBA")
                im.thumbnail((96, 96), Image.Resampling.LANCZOS)
                im.save(out_ic, format="PNG", optimize=True)
            except Exception:
                _make_backdrop(96).save(out_ic, format="PNG")
            icons.append({
                "code": code,
                "fileName": bp.name,
                "relPath": bp.relative_to(MODEL_MOD).as_posix(),
                "png": f"icons/{code}.png",
            })
    finally:
        casc.close()

    data_obj = {
        "generatedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
        "counts": {
            "units": sum(1 for x in items if x["category"] == "units"),
            "buildings": sum(1 for x in items if x["category"] == "buildings"),
            "effects": sum(1 for x in items if x["category"] == "effects"),
            "totalModels": len(items),
            "readyModels": sum(1 for x in items if x["ready"]),
            "icons": len(icons),
        },
        "items": items,
        "icons": icons,
    }

    (GALLERY_DIR / "data.js").write_text(
        "window.GALLERY_DATA = " + json.dumps(data_obj, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )
    (GALLERY_DIR / "index.html").write_text(INDEX_HTML.strip() + "\n", encoding="utf-8")
    (GALLERY_DIR / "styles.css").write_text(STYLES_CSS.strip() + "\n", encoding="utf-8")
    (GALLERY_DIR / "app.js").write_text(APP_JS.strip() + "\n", encoding="utf-8")

    elapsed = time.time() - t0
    print(f"[OK] 静态展示画廊已生成 ({elapsed:.1f}s): {GALLERY_DIR / 'index.html'}")
    print(f"     模型总数: {data_obj['counts']['totalModels']} | 贴图闭环: {data_obj['counts']['readyModels']} | 图标: {data_obj['counts']['icons']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
