#!/usr/bin/env python3
"""xf.py: dựng kiểu Xufei từ một file kịch bản dựng (JSON).

  python3 xf.py kiem kb.json                         soát nhịp, chữ, lề
  python3 xf.py xem  kb.json --ra bang.png           bảng khung để duyệt
  python3 xf.py xem  kb.json --ra thu.mp4            video xem thử 540x960, không tiếng
  python3 xf.py dung kb.json "<dự án CapCut>" --out thu.json     chạy thử, không đụng dự án
  python3 xf.py dung kb.json "<dự án CapCut>" --write [--tieng]  ghi thật (CapCut phải tắt)

Mọi thứ đi qua một danh sách "lớp" chung, nên bản xem thử và bản CapCut cùng toạ độ, cùng mốc giờ.
Định dạng kịch bản: references/kich-ban-json.md
"""
import json, os, sys, math, subprocess, hashlib, argparse, statistics, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
W, H = 1080, 1920
LE, PHAI, TREN, DUOI = 120, 960, 170, 1500          # vùng an toàn TikTok của kênh
F_KHOA = ROOT + "/assets/fonts/BeVietnamPro-Bold.ttf"
_med = "/Applications/CapCut.app/Contents/Resources/Font/SystemFont/CapCutSansText-Medium.otf"
F_DAN = _med if os.path.exists(_med) else F_KHOA
_dam = _med.replace("Medium", "Bold")
F_DOI = _dam if os.path.exists(_dam) else F_KHOA      # chữ đôi hai dòng, gần mẫu người dùng chọn nhất
PX = {F_KHOA: 5.0, _med: 6.2, _dam: 6.2}                       # px trên khung 1080 cho 1 đơn vị cỡ chữ CapCut
XAM = (213, 213, 211)                               # nền thẻ
CACHE = os.path.expanduser("~/Library/Caches/edit-kieu-xufei"); os.makedirs(CACHE, exist_ok=True)
NGHIENG = math.tan(math.radians(10))
VIDEO = (".mp4", ".mov", ".m4v")


def mau(s, d="#FFFFFF"):
    s = (s or d).lstrip("#"); return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def font(p, px): return ImageFont.truetype(p, max(6, int(round(px))))
def rong(t, p, px): return font(p, px).getlength(t)


def vua(t, p, toi_da, lon, nho):
    """Cỡ chữ lấp đầy bề ngang: từ càng ngắn chữ càng to (luật của kênh mẫu)."""
    px = 100 * toi_da / max(1, rong(t, p, 100) * 1.04)
    return max(nho, min(lon, px))


class Lop:
    """Một lớp trên timeline. tâm (cx, cy) tính bằng px; kf = {'s','x','y','a': [(giây lệch, giá trị)...]}"""
    def __init__(s, loai, t0, t1, tang, anh=None, cx=W / 2, cy=H / 2, kf=None, **k):
        s.loai, s.t0, s.t1, s.tang, s.anh, s.cx, s.cy, s.kf = loai, t0, t1, tang, anh, cx, cy, kf or {}
        s.__dict__.update({"chu": "", "co": 0, "font": F_KHOA, "mau": (255, 255, 255), "nghieng": False, "sang": False,
                           "file": None, "tu": 0.0, "ten": "", "tieng": 0.0, "tinh": 1.0, "phang": False, "doan": None}); s.__dict__.update(k)

    def gt(s, k, t, d):
        p = s.kf.get(k)
        if not p: return d
        u = t - s.t0
        if u <= p[0][0]: return p[0][1]
        for (a, x), (b, y) in zip(p, p[1:]):
            if u <= b: return x + (y - x) * (u - a) / max(1e-6, b - a)
        return p[-1][1]


# ---------- hình ----------
def khung_video(path, t):
    k = hashlib.md5(("%s|%.2f|%s" % (path, t, os.path.getmtime(path))).encode()).hexdigest()
    out = "%s/%s_000.png" % (CACHE, k)
    if not os.path.exists(out):
        g = CACHE + "/grab"
        if not os.path.exists(g): subprocess.run(["swiftc", "-suppress-warnings", "-O", HERE + "/grab.swift", "-o", g], check=True)
        subprocess.run([g, path, CACHE + "/" + k, "%.2f" % t], check=True)
    if not os.path.exists(out): raise SystemExit("Không đọc được khung %.2f của %s" % (t, path))
    return Image.open(out).convert("RGB")


def mo(path, t=0.5):
    if not path or not os.path.exists(path): raise SystemExit("Thiếu file hình: %s" % path)
    if path.lower().endswith(VIDEO): return khung_video(path, t)
    return ImageOps.exif_transpose(Image.open(path)).convert("RGBA" if path.lower().endswith(".png") else "RGB")


def kin(im, w=W, h=H, tam=(0.5, 0.5)): return ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS, centering=tam)


def bo_goc(im, r):
    m = Image.new("L", (im.width * 2, im.height * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 2, fill=255)
    im = im.convert("RGBA"); im.putalpha(m.resize(im.size, Image.LANCZOS)); return im


def giua(im, bong=0):
    """Đặt vào giữa tờ trong suốt 1080x1920 (CapCut co ảnh nhỏ cho vừa khung nên phải dùng tờ đủ khung)."""
    o = Image.new("RGBA", (W, H)); p = ((W - im.width) // 2, (H - im.height) // 2)
    if bong:
        b = Image.new("RGBA", (W, H)); a = im.getchannel("A").point(lambda v: int(v * .35))
        b.paste((0, 0, 0, 255), (p[0], p[1] + bong // 2), a); o = b.filter(ImageFilter.GaussianBlur(bong))
        if o.mode != "RGBA": o = o.convert("RGBA")
    o.alpha_composite(im, (max(0, p[0]), max(0, p[1])), (max(0, -p[0]), max(0, -p[1]))); return o


def nen_theo_anh(im):
    """Nền chuyển sắc lấy từ chính ảnh: mép trên lấy màu trên ảnh, mép dưới lấy màu dưới, giảm bão hoà."""
    a = np.asarray(im.convert("RGB").resize((8, 8), Image.BOX)).astype(float)
    def diu(c): g = c.mean(); return g + (c - g) * .75
    t, d = diu(a[:3].mean((0, 1))) * .95 + 12, diu(a[5:].mean((0, 1))) * .75
    y = np.linspace(0, 1, H)[:, None, None]
    return Image.fromarray(np.clip(np.broadcast_to(t * (1 - y) + d * y, (H, W, 3)), 0, 255).astype("uint8"))


def loe(k):
    """Hai tờ của cú loé sáng (light leak): 'cam' và 'trang'."""
    y, x = np.mgrid[0:H:8, 0:W:8].astype(float); u, v = x / W, y / H
    if k == "aves":
        g = np.clip((u + v * .18 - .72) / .46, 0, 1)[..., None] * .8; c = np.array([252, 253, 248]) * (1 - g) + np.array([221, 232, 54]) * g; a = 255 * np.clip(1.12 - .55 * np.abs(u + v * .18 - .5), 0, 1)
    elif k == "cam":
        g = np.clip(.35 + .75 * u - .25 * v, 0, 1)[..., None]
        c = np.array([236, 150, 60]) * (1 - g) + np.array([188, 62, 36]) * g; a = 205 + 40 * g[..., 0]
    else:
        g = np.clip(1.15 - np.hypot(u - .35, (v - .3) * 1.3), 0, 1)[..., None]
        c = np.array([255, 232, 160]) * (1 - g) + np.array([255, 254, 244]) * g; a = 242 + 13 * g[..., 0]
    im = np.dstack([c, a]); return Image.fromarray(np.clip(im, 0, 255).astype("uint8")).resize((W, H), Image.BICUBIC)


def anh_vien(t, px=46):
    f = font(F_KHOA, px); w = int(f.getlength(t)) + 72; h = 99
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    im = bo_goc(Image.new("RGB", (w, h), (254, 254, 254)), h // 2); ImageDraw.Draw(im).text((w / 2, h / 2 - 2), t, font=f, fill=(31, 38, 67, 255), anchor="mm")
    return im


def anh_hop(w, h, c):
    """Nền highlight dưới chữ: hình bình hành nghiêng 10 độ cùng hướng chữ nghiêng, góc bo nhẹ."""
    k = 3; ng = int(h * NGHIENG); m = Image.new("L", ((w + ng) * k, h * k), 0); d = ImageDraw.Draw(m); e = 8 * k
    d.polygon([(ng * k + e, e), (m.width - e, e), ((w) * k - e, h * k - e), (e, h * k - e)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(e * .8)).point(lambda v: max(0, min(255, (v - 90) * 6))).resize((w + ng, h), Image.LANCZOS)
    o = Image.new("RGBA", m.size, c + (0,)); o.putalpha(m); return o


def cat_vien(im, day=9):
    a = im.getchannel("A"); r = Image.new("L", im.size); v = a.filter(ImageFilter.MaxFilter(day * 2 + 1)).filter(ImageFilter.GaussianBlur(1.5))
    o = Image.new("RGBA", im.size); o.paste((255, 255, 255, 255), (0, 0), v); o.alpha_composite(im); return o


# ---------- kịch bản -> lớp ----------
def lop_canh(c, i, kb):
    t0, t1, L = c["t"], c["den"], []; k = c.get("loai", "clip"); f = c.get("file"); d = t1 - t0
    if f and not os.path.isabs(f): f = os.path.join(kb["_goc"], f)
    ten = "canh%02d" % i; giu = float(c.get("tu", 0))
    A = lambda im, tang, **q: L.append(Lop("anh", t0, t1, tang, im, ten=ten, **q))
    zoom = {"s": [(0, c.get("zoom", [1.0, 1.0])[0]), (d, c.get("zoom", [1.0, 1.0])[-1])]}
    if "loi" in c:                                         # đoạn lời gốc: clip người dẫn có tiếng chạy liền dưới mọi cảnh
        v = c.get("clip", kb.get("clip_nguoi")); v = v if os.path.isabs(v) else os.path.join(kb["_goc"], os.path.expanduser(v)); kf = {}
        if k == "nguoi":
            nx, ny = kb.get("neo_mat", [W / 2, H / 2]); z0, z1 = c.get("zoom", [1.0, 1.03]); q = [(0, z0), (d, z1)]
            if c.get("phong"): q = [(0, z0), (.13, c["phong"])]
            if not c.get("co"): kf = {"s": q, "x": [(o, W / 2 + (W / 2 - nx) * (z - 1)) for o, z in q], "y": [(o, H / 2 + (H / 2 - ny) * (z - 1)) for o, z in q]}
        L.append(Lop("video", t0, t1, -1, kin(mo(v, c["loi"] + d / 2)), kf=kf, file=v, tu=float(c["loi"]), ten="loi%02d" % i, tieng=1.0))
        if k == "nguoi" and c.get("co") and c.get("troi"):   # máy tiến rất chậm đều cả cảnh, chỉ 2 keyframe cỡ
            z0 = c["co"]; z1 = z0 * c.get("troi", 1.0); q = [(0, z0), (d, z1)]
            L[-1].kf = {"s": q}; L[-1].cx, L[-1].cy = W / 2 + (W / 2 - nx) * (z0 - 1), H / 2 + (H / 2 - ny) * (z0 - 1)
        elif k == "nguoi" and c.get("co"):                   # cỡ người đứng yên cả cảnh, không phóng: êm mắt cho clip trò chuyện
            z = L[-1].tinh = c["co"]; L[-1].cx, L[-1].cy = W / 2 + (W / 2 - nx) * (z - 1), H / 2 + (H / 2 - ny) * (z - 1)
        if k == "nguoi": k = "_xong"
    if k == "_xong": pass
    elif k in ("nguoi", "clip"):
        im = kin(mo(f, giu + d / 2)) if f else kin(Image.new("RGB", (9, 16), (58, 60, 66)))
        kf = {"s": [(0, 1.0), (.13, c["phong"])]} if c.get("phong") else zoom
        L.append(Lop("video" if f and f.lower().endswith(VIDEO) else ("cho" if not f else "anh"), t0, t1, 0, im, kf=kf, file=f, tu=giu, ten=ten))
    elif k == "anh":
        kf = dict(zoom)
        if c.get("soi"):                                   # [x, y, độ phóng, lúc bắt đầu] phóng vào chi tiết
            x, y, z, s = c["soi"]; e = min(d, s + .3)
            lim = lambda v, m: max(-m, min(m, v))
            dx, dy = lim((.5 - x) * W * z, (z - 1) * W / 2), lim((.5 - y) * H * z, (z - 1) * H / 2)
            kf = {"s": [(s, 1.0), (e, z)], "x": [(s, W / 2), (e, W / 2 + dx)], "y": [(s, H / 2), (e, H / 2 + dy)]}
        A(kin(mo(f), tam=c.get("tam", (.5, .5))), 0, kf=kf)
    elif k == "anh_khung":                                 # ảnh nguyên khung trên nền lấy màu từ ảnh
        im = mo(f).convert("RGB"); w = W; h = min(1240, int(im.height * W / im.width)); im = kin(im, w, h)
        A(nen_theo_anh(im) if c.get("nen", "anh") == "anh" else Image.new("RGB", (W, H), mau(c["nen"])), 0)
        cy = c.get("y", 850); vao = c.get("vao", "truot")
        A(giua(im.convert("RGBA")), 1, cy=cy, kf={"x": [(0, -W / 2), (.33, W / 2)]} if vao == "truot" else {})
        if c.get("nhan"): L.append(Lop("anh", t0 + .4, t1, 5, giua(anh_vien(c["nhan"], 38)), cy=max(TREN + 50, cy - h / 2 - 70), ten=ten))
    elif k == "the":                                       # thẻ bo góc xếp trên nền phẳng
        A(Image.new("RGB", (W, H), mau(c.get("nen"), "#D5D5D3")), 0)
        fs = c["cac_the"]; n = len(fs); hh = c.get("cao", {1: 1100, 2: 690, 3: 470}[min(n, 3)]); kh = 28
        y0 = (H - n * hh - (n - 1) * kh) / 2
        for j, q in enumerate(fs):
            p = q["file"] if os.path.isabs(q["file"]) else os.path.join(kb["_goc"], q["file"]); s = q.get("t", t0 + .1 * j)
            im = bo_goc(kin(mo(p), PHAI - LE, hh), 48)
            L.append(Lop("anh", s, t1, 1, giua(im), cy=y0 + j * (hh + kh) + hh / 2, kf={"x": [(0, -W / 2), (.33, W / 2)]}, ten=ten))
    elif k == "luoi":                                      # lưới 2x2 chi tiết
        A(Image.new("RGB", (W, H), mau(c.get("nen"), "#000000")), 0); a = 412; g = 16
        for j, p in enumerate(c["cac_anh"][:4]):
            p = p if os.path.isabs(p) else os.path.join(kb["_goc"], p)
            L.append(Lop("anh", t0 + .1 * j, t1, 1, giua(kin(mo(p), a, a).convert("RGBA")), cx=W / 2 + (a + g) / 2 * (1 if j % 2 else -1),
                         cy=c.get("y", 900) + (a + g) / 2 * (1 if j > 1 else -1), kf={"a": [(0, 0), (.13, 1)]}, ten=ten))
    elif k == "tach_nen":                                  # người tách nền viền trắng, nền là chính ảnh làm mờ
        im = mo(f)
        if im.mode != "RGBA" or im.getchannel("A").getextrema()[0] > 10: raise SystemExit("tach_nen cần PNG đã tách nền: %s" % f)
        n = c.get("nen_file"); n = (n if os.path.isabs(n) else os.path.join(kb["_goc"], n)) if n else None
        A(kin(mo(n)).filter(ImageFilter.GaussianBlur(26)) if n else Image.new("RGB", (W, H), XAM), 0)
        im = ImageOps.contain(im.crop(im.getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()), (PHAI - LE, 1100), Image.LANCZOS); im = cat_vien(ImageOps.expand(im, 14, (0, 0, 0, 0)))
        A(giua(im, 18), 1, cy=c.get("y", 1090), kf={"s": [(0, .94), (.12, 1.03), (.2, 1.0)]})
        if c.get("nhan"): L.append(Lop("anh", t0 + .25, t1, 5, giua(anh_vien(c["nhan"], 38)), cy=c.get("y_nhan", 400), ten=ten))
    elif k == "nen": A(Image.new("RGB", (W, H), mau(c.get("nen"), "#D5D5D3")), 0)
    else: raise SystemExit("Loại cảnh lạ: %s" % k)
    v = c.get("chuyen", "cat")
    if v == "sang" and t0 > 0:                             # loé sáng êm màu AVES khi sang chủ đề mới
        L.append(Lop("anh", t0 - .13, t0 + .33, 3.5, loe("aves"), kf={"a": [(0, 0), (.13, .62), (.42, 0)]}, ten="loe"))
    elif v == "loe" and t0 > 0:                              # đỏ cam 3 khung, trắng 2 khung, đỏ cam 4 khung: khoảng 0,3 giây
        L.append(Lop("anh", t0 - .1, t0 + .17, 6, loe("cam"), kf={"a": [(0, 0), (.08, .8), (.16, .8), (.27, 0)]}, ten="loe"))
        L.append(Lop("anh", t0 - .06, t0 + .09, 7, loe("trang"), kf={"a": [(0, 0), (.05, 1), (.08, 1), (.15, 0)]}, ten="loe"))
    elif v not in ("cat", "loe", "sang"): raise SystemExit("Chuyển cảnh lạ: %s (chỉ có cat, loe)" % v)
    return L


def chu(t, x, cy, px, f, t0, t1, kf=None, can="giua", **k):
    w = rong(t, f, px); cx = {"giua": x, "trai": x + w / 2, "phai": x - w / 2}[can]
    kf = dict(kf or {}); return Lop("chu", t0, t1, 8, None, cx, cy, kf, chu=t, co=px, font=f, **k)


def em_y(y, dy, d=.2):
    """Trồi nhẹ từ dưới lên, đúng 2 keyframe: nhiều hơn thì CapCut chạy giật."""
    return [(0, y + dy), (d, y)]


# ---------- clip dựng sẵn nền trong suốt: mọi ảnh, nền highlight, viên nhãn có chuyển động ----------
def ra(u, d): v = min(1, max(0, u / d)); return 1 - (1 - v) ** 3      # nhanh rồi hãm êm, không gãy khúc
VAO = {  # u (giây) -> (sx, sy, dx, dy, độ rõ)
    "phai": lambda u: (1, 1, 170 * (1 - ra(u, .5)), 0, ra(u, .3)), "trai": lambda u: (1, 1, -170 * (1 - ra(u, .5)), 0, ra(u, .3)),
    "len": lambda u: (1, 1, 0, 70 * (1 - ra(u, .45)), ra(u, .3)), "bung": lambda u: (.35 + .65 * ra(u, .26), .15 + .85 * ra(u, .3), 0, 0, ra(u, .08)),
    "no": lambda u: (.8 + .2 * ra(u, .25),) * 2 + (0, 0, ra(u, .18))}


class Mov(Lop):
    """phan = [(tờ 1080x1920, tâm x, tâm y, lúc bắt đầu, kiểu vào)]; vẽ dưới điểm ảnh, ghi thành ProRes 4444 nên CapCut không cần keyframe."""
    def __init__(s, t0, t1, tang, phan, ten): Lop.__init__(s, "mov", t0, t1, tang, ten=ten); s.phan = phan; s._yen = None
    def ve(s, u):
        yen = all(u - a >= .55 for *_, a, _k in s.phan)
        if yen and s._yen is not None: return s._yen
        o = Image.new("RGBA", (W, H))
        for im, cx, cy, a, k in s.phan:
            if u < a - 1e-6: continue
            sx, sy, dx, dy, m = VAO[k](u - a + 1 / 30); X, Y = cx + dx, cy + dy
            q = im.transform((W, H), Image.AFFINE, (1 / sx, 0, W / 2 - X / sx, 0, 1 / sy, H / 2 - Y / sy), Image.BICUBIC)
            if m < 1: q.putalpha(q.getchannel("A").point(lambda v: int(v * m + .5)))
            o.alpha_composite(q)
        if yen: s._yen = o
        return o
    def ghi(s):
        n = int(round((s.t1 - s.t0) * 30)) + 4; h = hashlib.md5(repr([(hashlib.md5(p[0].tobytes()).hexdigest(),) + tuple(p[1:]) for p in s.phan] + [n, "v1"]).encode()).hexdigest()[:10]
        out = CACHE + "/lop/xf_%s_%s.mov" % (s.ten, h); e = CACHE + "/enc_alpha"; os.makedirs(CACHE + "/lop", exist_ok=True)
        if os.path.exists(out): return out
        if not os.path.exists(e): subprocess.run(["swiftc", "-suppress-warnings", "-O", HERE + "/enc_alpha.swift", "-o", e], check=True)
        tam = out[:-4] + ".tam.mov"; p = subprocess.Popen([e, tam, str(W), str(H), "30"], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL); cu = None
        for i in range(n):
            im = s.ve(i / 30)
            if cu is None or im is not cu[0]:
                b = np.asarray(im).astype(np.uint16); al = b[..., 3:]; cu = (im, np.dstack([(b[..., [2, 1, 0]] * al + 127) // 255, al]).astype("uint8").tobytes())
            p.stdin.write(cu[1])
        p.stdin.close()
        if p.wait(): raise SystemExit("Mã hoá clip trong suốt lỗi")
        os.replace(tam, out); return out


def quang(t, f, px, nghieng, r, a, m=(255, 255, 255)):
    """Tờ chữ trắng làm nhoè: quầng sáng mờ dưới chữ trắng, hoặc lúc chữ từ nhoè thành nét."""
    im = Image.new("L", (W, H)); ImageDraw.Draw(im).text((W / 2, H / 2), t, font=font(f, px), fill=255, anchor="mm")
    if nghieng: im = im.transform(im.size, Image.AFFINE, (1, NGHIENG, -NGHIENG * H / 2, 0, 1, 0), Image.BICUBIC)
    o = Image.new("RGBA", (W, H), tuple(m) + (0,)); o.putalpha(im.filter(ImageFilter.GaussianBlur(px * r)).point(lambda v: min(255, int(v * a)))); return o


def lop_nhan(g, kb, nh):
    """Từ quan trọng phía trên đầu. vao: len (trồi lên), tung_tu (từng từ trồi lên theo "moc"), phong (nở ra), nhoe (nhoè thành nét)."""
    t0, t1, L = g["t"], g["den"], []; s = g["nhan"]; hop = g.get("hop"); trang = (255, 255, 255); lime = hop and kb.get("kieu_nhan") == "lime"; hop = hop and not lime
    px = vua(s, F_DOI, (PHAI - LE) - (130 if hop else 40), g.get("lon", 112), 70); w = rong(s, F_DOI, px); cao = int(px * 1.28); nua = w / 2 + (52 if hop else 0)
    tk = g.get("t_nhan", t0); y = g.get("y", 380); yc = y - (px * .02 if hop else 0); vao = g.get("vao", "len")
    def sang(t, x, yy, c, ngh, a, b, kf): L.append(Lop("anh", a + kf, b, 7, quang(t, F_DOI, c, ngh, .13, .6, nh if lime and ngh else trang), x, yy, {"a": [(0, 0), (.2, 1)]}, ten="quang"))
    if hop:                                                 # nền mở như viên nhãn của kênh mẫu: dẹt rồi bung, quá đà một chút
        L.append(Mov(tk, t1, 4, [(giua(anh_hop(int(w + 84), cao, nh)), W / 2, y, 0, "bung")], "hop"))
    st = dict(nghieng=True, mau=nh if lime else mau(kb.get("mau_toi"), "#1F2643") if hop else trang, phang=not lime, ten="nhan"); tu = s.split() if vao == "tung_tu" else [s]
    moc = g.get("moc") or [tk + (.07 if hop else 0) + .12 * j for j in range(len(tu))]; x = W / 2 - w / 2
    for j, (z, a) in enumerate(zip(tu, moc)):
        if vao in ("chu_cai", "giua"):                      # chuỗi đoạn nối nhau trên một track, đoạn cuối là chữ đủ để còn sửa được
            n = len(z); ks = [(0, e) for e in range(1, n + 1) if z[e - 1] != " "] if vao == "chu_cai" else [(max(0, n // 2 - e), min(n, n // 2 + e)) for e in range(1, n // 2 + 2)]
            ks = [q for i, q in enumerate(ks) if i == 0 or q != ks[i - 1]]
            for i, (u, e) in enumerate(ks):
                q = z[u:e]; h = len(q) - len(q.lstrip()); q = q.strip(); a0 = a + i / 30; a1 = a + (i + 1) / 30 if i < len(ks) - 1 else t1
                L.append(chu(q, W / 2 - w / 2 + rong(z[:u + h], F_DOI, px), yc, px, F_DOI, a0, a1, {}, can="trai", **st))
            if not hop: sang(z, W / 2, yc, px, True, a + len(ks) / 30, t1, 0)
            continue
        b = rong(z, F_DOI, px); x = W / 2 - w / 2 + (rong(" ".join(tu[:j]) + " ", F_DOI, px) if j else 0); cx = x + b / 2
        kf = {"phong": {"s": [(0, .75), (.2, 1)], "a": [(0, 0), (.17, 1)]}, "nhoe": {"a": [(0, 0), (.27, 1)]}}.get(vao) or {"y": em_y(yc, px * .35), "a": [(0, 0), (.12, 1)]}
        L.append(chu(z, cx, yc, px, F_DOI, a, t1, kf, **st))
        if not hop: sang(z, cx, yc, px, True, a, t1, .2)
        if vao == "nhoe": L.append(Lop("anh", a, a + .33, 7, quang(z, F_DOI, px, True, .11, 1.3), cx, yc, {"a": [(0, .9), (.33, 0)]}, ten="nhoe"))
    if g.get("dan"):                                        # chữ dẫn đứng gần chỗ từ khoá, từ khoá tới thì bị đẩy lên
        c = vua(g["dan"], F_DOI, PHAI - LE, kb.get("co_dan", 66), 44); yd = y - cao / 2 - c * .5 - 22; u = tk - t0
        kf = {"a": [(0, 0), (.17, 1)]}
        if u > .25: kf["y"] = [(u + o, v) for o, v in em_y(yd, 62)]
        L.append(chu(g["dan"], W / 2, yd, c, F_DOI, t0, t1, kf, phang=True, ten="dan")); sang(g["dan"], W / 2, yd, c, False, t0, t1, u + .2 if u > .25 else .1)
    if g.get("phu"):
        a = g.get("t_phu", tk + .4); yp = y + cao / 2 + 40; L.append(chu(g["phu"], min(PHAI, W / 2 + nua), yp, 50, F_DOI, a, t1, {"a": [(0, 0), (.17, 1)]}, can="phai", phang=True, ten="phu"))
    return L


def lop_chu(g, kb):
    t0, t1, L = g["t"], g["den"], []; nh = mau(kb.get("mau_nhan"), "#D8E64A"); y = g.get("y", 420)
    if "sub" in g:
        px = vua(g["sub"], F_DAN, PHAI - LE, 54, 38); return [chu(g["sub"], W / 2, y, px, F_DAN, t0, t1, ten="sub")]
    if "cot" in g:                                          # sub xếp cột cạnh người nói, hiện từng dòng
        can = g.get("can", "phai"); x = g.get("x", 400 if can == "phai" else 680)
        ts = g.get("moc") or [t0 + .28 * j for j in range(len(g["cot"]))]
        return [chu(s, x, y + 62 * j, 52, F_DAN, a, t1, can=can, ten="cot") for j, (s, a) in enumerate(zip(g["cot"], ts))]
    if "vien" in g:
        ims = [anh_vien(s) for s in g["vien"]]; hang = [[]]
        for j, im in enumerate(ims):
            if hang[-1] and sum(ims[q].width + 18 for q in hang[-1]) + im.width > PHAI - LE: hang.append([])
            hang[-1].append(j)
        ts = g.get("moc") or [t0 + .7 * j for j in range(len(ims))]
        ph = []
        for r, h in enumerate(hang):
            x = W / 2 - (sum(ims[q].width for q in h) + 18 * (len(h) - 1)) / 2
            for q in h: ph.append((giua(ims[q]), x + ims[q].width / 2, y + r * 117, ts[q] - min(ts), "no")); x += ims[q].width + 18
        L.append(Mov(min(ts), t1, 5, ph, "vien"))
        return L
    if "doi" in g:                                          # hai dòng cùng cỡ căn trái: trắng rồi màu nhấn, chữ đứng, chỉ hiện dần
        px = kb.get("co_doi", 74); x = g.get("x", 130); em = {"a": [(0, 0), (.2, 1)]}; y = g.get("y", kb.get("y_doi", 1230)); ts = (t0, g.get("t2", t0))
        return [chu(z, x, y + px * 1.24 * j, px, F_DOI, ts[j], t1, em, can="trai", ten="doi", mau=nh if j else (255, 255, 255)) for j, z in enumerate(g["doi"])]
    if "nhan" in g: return lop_nhan(g, kb, nh)
    s = g["khoa"]; px = vua(s, F_KHOA, (PHAI - LE) * .97, g.get("lon", 230), 92); w = rong(s, F_KHOA, px)
    m = nh if g.get("mau") else (255, 255, 255); ngh = g.get("nghieng", True); tk = g.get("t_khoa", t0 + (.25 if g.get("dan") else 0))
    trai, ph = W / 2 - w / 2, W / 2 + w / 2; vao = g.get("vao", "phai"); st = dict(nghieng=ngh, sang=not g.get("mau"), mau=m, ten="khoa")
    if vao == "go":                                         # gõ chữ: tối đa 6 nhịp, mỗi nhịp 0,1 giây
        n = min(6, len(s)); b = [round(len(s) * (j + 1) / n) for j in range(n)]
        for j, e in enumerate(b): L.append(chu(s[:e], trai, y, px, F_KHOA, tk + .1 * j, tk + .1 * (j + 1) if j < n - 1 else t1, can="trai", **st))
    else:
        kf = {"phai": {"x": [(0, W + w / 2), (.17, W / 2)]}, "phong": {"s": [(0, .65), (.2, 1)], "a": [(0, 0), (.17, 1)]},
              "trai": {"x": [(0, -w / 2), (.17, W / 2)]}, "hien": {}}[vao]
        L.append(chu(s, W / 2, y, px, F_KHOA, tk, t1, kf, **st))
    if g.get("dan"): L.append(chu(g["dan"], max(LE, trai), y - px * .62 - 30, 50, F_DAN, t0, t1, can="trai", ten="dan"))
    if g.get("phu"): L.append(chu(g["phu"], min(PHAI, ph), y + px * .62 + 34, 50, F_DAN, g.get("t_phu", tk + .4), t1, can="phai", ten="phu"))
    if g.get("so"): L.append(chu(str(g["so"]), W / 2, y - px * .62 - 40, 72, F_KHOA, t0, t1, ten="so", mau=nh))
    return L


def doc(p):
    kb = json.load(open(p)); kb["_goc"] = os.path.dirname(os.path.abspath(p)); return kb


def day_theo_y(L, c, kb):
    """day = [[giây lệch trong cảnh, cỡ], [giây, cỡ]]: Khung tiến đều theo cả câu, khoảng 3 giây như Xu Fei, lùi về bằng cắt cảnh khi sang ý mới.
    Kênh anh Thanh hạn chế zoom: Cả clip 1 đến 2 lần, chỉ ở câu quan trọng nhất. Cảnh vẫn là MỘT đoạn liền, không tách. Đẩy ngắn hơn 2 giây hoặc lùi ngắn hơn 0,6 giây bị chặn vì nhìn sẽ giật."""
    v = next(l for l in L if l.loai == "video" and l.tang == -1); nx, ny = kb.get("neo_mat", [W / 2, H / 2]); q = [(round(a * 30) / 30, z) for a, z in c["day"]]
    if len(q) != 2 or q[-1][0] > c["den"] - c["t"] + .001: raise SystemExit("day ở cảnh %.2f cần đúng 2 điểm nằm trong cảnh" % c["t"])
    for (a, y), (b, z) in zip(q, q[1:]):
        if b - a < (1.99 if z > y else .59): raise SystemExit("day ở cảnh %.2f quá gấp" % c["t"])
    v.kf = {"s": q, "x": [(t, W / 2 + (W / 2 - nx) * (z - 1)) for t, z in q], "y": [(t, H / 2 + (H / 2 - ny) * (z - 1)) for t, z in q]}; v.tinh = 1.0
    return L


def nhan_zoom(L, c, kb):
    """nhan_zoom = [giây lệch trong cảnh lúc đọc từ nhấn, cỡ lúc to nhất, số giây giữ hoặc null].
    null: Giữ nguyên cỡ to tới hết cảnh, cảnh sau (ý mới) cắt về cỡ thường, là cách Xu Fei dùng nhiều nhất. Có số giây: Giữ xong lùi êm về trong 0,75 giây.
    Vào 7 khung tốc độ đều (Xu Fei 4 đến 7 khung). Cảnh vẫn là MỘT đoạn clip liền, 2 hoặc 4 keyframe, mỗi cảnh tối đa một cú."""
    v = next(l for l in L if l.loai == "video" and l.tang == -1); nx, ny = kb.get("neo_mat", [W / 2, H / 2]); z0 = c.get("co", 1.0); t, z1, giu = c["nhan_zoom"]
    a = round(t * 30) - 3; m = [(a, z0), (a + 7, z1)]
    if giu is not None: b = a + 7 + round(giu * 30); m += [(b, z1), (b + 22, z0)]
    q = [(i / 30, z) for i, z in m]
    if a < 0 or q[-1][0] > c["den"] - c["t"] + .001: raise SystemExit("Cú nhấn ở cảnh %.2f không đủ chỗ" % c["t"])
    v.kf = {"s": q, "x": [(t, W / 2 + (W / 2 - nx) * (z - 1)) for t, z in q], "y": [(t, H / 2 + (H / 2 - ny) * (z - 1)) for t, z in q]}; v.tinh = 1.0; v.nhan = True
    return L


def cac_lop(kb):
    L = []
    for i, c in enumerate(kb["canh"]): q = lop_canh(c, i, kb); L += nhan_zoom(q, c, kb) if c.get("nhan_zoom") else day_theo_y(q, c, kb) if c.get("day") else q
    for g in kb.get("chu", []): L += lop_chu(g, kb)
    P = lambda f: f if os.path.isabs(f) else os.path.join(kb["_goc"], os.path.expanduser(f))
    if kb.get("phu_tren"):                                  # lớp xám mờ chỉ ở vùng chữ phía trên, tan hết trước khi tới mặt
        y0, y1 = kb.get("phu_tren_y", [400, 640]); u = np.clip((np.arange(H) - y0) / (y1 - y0), 0, 1); im = np.zeros((H, W, 4), "uint8")
        im[..., :3] = mau(kb.get("mau_phu_tren"), "#2A2E3A"); im[..., 3] = (255 * kb["phu_tren"] * (1 - u * u * (3 - 2 * u)))[:, None].round(); L.append(Lop("anh", 0, kb.get("phu_tren_den", dai(kb)), 1, Image.fromarray(im), ten="phutren"))
    if kb.get("phu_toi"):                                   # lớp chuyển sắc màu thương hiệu dưới chữ, giữ nguyên cả clip
        y = np.linspace(0, 1, H); a = np.clip((y - .5) / .3, 0, 1) * kb["phu_toi"] + np.clip(1 - y / .3, 0, 1) * kb["phu_toi"] * .7
        im = np.zeros((H, W, 4), "uint8"); im[..., :3] = mau(kb.get("mau_toi"), "#1F2643"); im[..., 3] = (a * 255)[:, None]; L.append(Lop("anh", 0, dai(kb), 1, Image.fromarray(im), ten="phutoi"))
    for q in kb.get("the_tren", []):                        # thẻ ảnh phía trên đầu, người dẫn vẫn nói bên dưới
        h = q.get("cao", 440); cy = q.get("y", 400); em = {"a": [(0, 0), (.25, 1)]}   # thẻ và nhãn gộp chung một clip
        if q.get("files"):                                  # dải ảnh nối nhau, từng ảnh trồi lên
            n = len(q["files"]); g = 16; w = (PHAI - LE - g * (n - 1)) // n; ms = q.get("moc") or [q["t"] + .22 * i for i in range(n)]
            ph = [(giua(bo_goc(kin(mo(P(f)), w, h, (q.get("tams") or [(.5, .5)] * n)[i]), 32), 14), LE + w / 2 + i * (w + g), cy, ms[i] - q["t"], "len") for i, f in enumerate(q["files"])]
        else:
            k = "trai" if q.get("tu_trai") else "phai"; to = giua(bo_goc(kin(mo(P(q["file"])), PHAI - LE, h, q.get("tam", (.5, .5))), 40), 14)
            if q.get("nhan"): v = anh_vien(q["nhan"], 36); to.alpha_composite(v, (LE + 24, int(H / 2 - h / 2 + 4 - v.height / 2)))
            ph = [(to, W / 2, cy, 0, k)]
        L.append(Mov(q["t"], q["den"], 3, ph, "thetren"))
        if q.get("nguon"): L.append(chu(q["nguon"], PHAI, cy + h / 2 + 32, 30, F_DAN, q["t"], q["den"], em, can="phai", ten="nguon"))
    for q in kb.get("logo", []):
        im = Image.open(P(q["file"])).convert("RGBA"); w = q.get("rong", 380); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        L.append(Lop("anh", q["t"], q["den"], 5, giua(im), cy=q.get("y", 330), kf={"a": [(0, 0), (.25, 1)]}, ten="logo"))
    return L


# ---------- vẽ xem thử ----------
SANG, BONG = .19, .095      # độ đậm quầng sáng và bóng đen của chữ. CapCut vẽ dày hơn Pillow, .75 bị chê nhiều quá
_v = {}
def ve_chu(l):
    k = (l.chu, l.co, l.font, l.mau, l.nghieng, l.sang, l.phang, str(l.doan))
    if k in _v: return _v[k]
    f = font(l.font, l.co); w = int(f.getlength(l.chu)); p = int(l.co * .7); im = Image.new("RGBA", (w + 2 * p, int(l.co * 1.5) + 2 * p))
    c = Image.new("L", im.size); ImageDraw.Draw(c).text((im.width / 2, im.height / 2), l.chu, font=f, fill=255, anchor="mm")
    if l.nghieng: c = c.transform(c.size, Image.AFFINE, (1, NGHIENG, -NGHIENG * c.height / 2, 0, 1, 0), Image.BICUBIC)
    if not l.phang: b = c.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * BONG * 1.3)); im.paste((0, 0, 0, 255), (0, 3), b)
    if l.sang:
        q = c.filter(ImageFilter.GaussianBlur(l.co * .09)).point(lambda v: int(min(1, SANG * 1.8) * v)); s = Image.new("RGBA", im.size); s.paste((255, 255, 255, 255), (0, 0), q); im.alpha_composite(s)
    s = Image.new("RGBA", im.size); s.paste((l.mau if not l.doan else (255, 255, 255)) + (255,), (0, 0), c); im.alpha_composite(s)
    for a, m in (l.doan or {}).items():                      # tô màu riêng một đoạn trong dòng
        i = l.chu.index(a); x0 = im.width / 2 - f.getlength(l.chu) / 2; b = (int(x0 + f.getlength(l.chu[:i])), 0, int(x0 + f.getlength(l.chu[:i + len(a)])), im.height); im.paste(Image.new("RGBA", (b[2] - b[0], im.height), m + (255,)), b[:2], c.crop(b))
    _v[k] = im; return im


_k = {}
def khung_kin(f, t):
    q = (f, round(t * BUOC) / BUOC)
    if q not in _k:
        if len(_k) > 40: _k.clear()
        _k[q] = kin(khung_video(*q))
    return _k[q]
BUOC = 5                                                   # xem thử lấy 5 khung hình mỗi giây từ clip


def khung(L, t, w=W, dong=None):
    r = w / W; o = Image.new("RGB", (w, round(H * r)))
    for l in sorted((l for l in L if l.t0 <= t < l.t1), key=lambda l: l.tang):
        im = None if l.loai == "mov" else ve_chu(l) if l.loai == "chu" else (dong[id(l)] if dong else khung_kin(l.file, l.tu + t - l.t0)) if l.loai == "video" else l.anh; s = l.gt("s", t, l.tinh) * r * (W / im.width if l.loai == "video" and im else 1); x, y = l.gt("x", t, l.cx) * r, l.gt("y", t, l.cy) * r; a = l.gt("a", t, 1)
        if l.loai == "mov": q = l.ve(t - l.t0).resize(o.size, Image.BILINEAR); o.paste(q, (0, 0), q); continue
        if dong and l.loai == "video":
            o = im.convert("RGB").transform(o.size, Image.AFFINE, (1 / s, 0, im.width / 2 - x / s, 0, 1 / s, im.height / 2 - y / s), Image.BICUBIC); continue
        sx, sy = s * l.gt("sx", t, 1), s * l.gt("sy", t, 1)
        key = (id(im), round(sx, 4), round(sy, 4)) if not (dong and l.loai == "video") else ("v", id(l), t)
        if key not in _v or len(_v) > 400:
            if len(_v) > 400: _v.clear()
            _v[key] = im.resize((max(1, round(im.width * sx)), max(1, round(im.height * sy))), Image.BILINEAR)
        q = _v[key]
        if a < 1: q = q.convert("RGBA"); q.putalpha(q.getchannel("A").point(lambda v: int(v * a)))
        o.paste(q, (round(x - q.width / 2), round(y - q.height / 2)), q if q.mode == "RGBA" else None)
    return o


def dai(kb): return max(c["den"] for c in kb["canh"])


def doc_wav(p):                                             # đọc tay vì module wave không hiểu WAVE mở rộng
    b = open(p, "rb").read(); i = 12
    while b[i:i + 4] != b"data": i += 8 + int.from_bytes(b[i + 4:i + 8], "little")
    n = int.from_bytes(b[i + 4:i + 8], "little") // 2 * 2; return np.frombuffer(b[i + 8:i + 8 + n], "<i2").astype(float)


def xem(kb, ra):
    L = cac_lop(kb); D = dai(kb)
    if ra.lower().endswith(".mp4"):
        e = CACHE + "/enc"
        if not os.path.exists(e): subprocess.run(["swiftc", "-suppress-warnings", "-O", HERE + "/enc.swift", "-o", e], check=True)
        VW, VH = 720, 1280; tam = CACHE + "/hinh_tam_%d.mp4" % os.getpid(); mo_ = {}
        for n in ("doan", "ghep"):
            if not os.path.exists(CACHE + "/" + n): subprocess.run(["swiftc", "-suppress-warnings", "-O", HERE + "/%s.swift" % n, "-o", CACHE + "/" + n], check=True)
        V = [l for l in L if l.loai == "video"]; p = subprocess.Popen([e, tam, str(VW), str(VH), "30"], stdin=subprocess.PIPE)
        NW = max(1, min(4, (os.cpu_count() or 2) // 2)); n = int(round(D * 30)); ong = []; j = None
        for q in range(NW):
            a, b = os.pipe(); pid = os.fork()
            if pid == 0:
                j = q; os.close(a); p.stdin.close(); [os.close(f) for f, _ in ong]; ra_ = os.fdopen(b, "wb"); break
            os.close(b); ong.append((a, pid))
        if j is None:
            fs = [os.fdopen(a, "rb") for a, _ in ong]; loi_ = False
            for i in range(n):
                b = fs[i % NW].read(VW * VH * 4)
                if len(b) != VW * VH * 4: loi_ = True; break
                p.stdin.write(b)
            [f.close() for f in fs]; loi_ = any([os.waitpid(q, 0)[1] != 0 for _, q in ong]) or loi_
            if loi_: p.kill(); raise SystemExit("Vẽ khung lỗi")
        else: import signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL)
        for i in range(n if j is not None else 0):          # đọc clip đủ 30 hình/giây, lấy thưa sẽ trông giật
            t = i / 30 + 1e-4; dong = {}
            for l in V:
                if not l.t0 <= t < l.t1: continue
                if id(l) not in mo_:
                    w, h, _ = map(float, subprocess.run([CACHE + "/grab", l.file, "-"], capture_output=True, text=True, check=True).stdout.split()); w = int(round(VH * w / h / 2)) * 2
                    mo_[id(l)] = (subprocess.Popen([CACHE + "/doan", l.file, "%.4f" % l.tu, "%.4f" % (l.t1 - l.t0 + .1), str(w), str(VH)], stdout=subprocess.PIPE), w)
                q, w = mo_[id(l)]; b = q.stdout.read(w * VH * 4)
                if len(b) == w * VH * 4: l._tho = (b, w)
                if i % NW == j: dong[id(l)] = kin(Image.frombuffer("RGBA", (l._tho[1], VH), l._tho[0], "raw", "BGRA", 0, 1), VW, VH)
            if i % NW == j: ra_.write(khung(L, t, VW, dong or {0: 0}).convert("RGBA").tobytes("raw", "BGRA"))
        if j is not None:
            ra_.close()
            for q, _ in mo_.values(): q.stdout.close(); q.terminate()
            os._exit(0)
        p.stdin.close()
        for q, _ in mo_.values(): q.stdout.close(); q.terminate()
        if p.wait(): raise SystemExit("Mã hoá video lỗi")
        co = [l for l in V if l.tieng]
        if co:                                              # ráp tiếng thành một file wav liền rồi mới gắn vào hình
            nguon = {}; ca = np.zeros(int(D * 44100) + 1)
            for l in co:
                if l.file not in nguon:
                    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@44100", "-c", "1", l.file, CACHE + "/g_%d.wav" % os.getpid()], check=True)
                    nguon[l.file] = doc_wav(CACHE + "/g_%d.wav" % os.getpid())
                x = nguon[l.file][int(l.tu * 44100):int((l.tu + l.t1 - l.t0) * 44100)]; u = int(l.t0 * 44100); x = x[:len(ca) - u]; ca[u:u + len(x)] += x * l.tieng
            w = wave.open(CACHE + "/ca_%d.wav" % os.getpid(), "wb"); w.setparams((1, 2, 44100, 0, "NONE", "")); w.writeframes(np.clip(ca, -32768, 32767).astype("<i2").tobytes()); w.close()
            subprocess.run([CACHE + "/ghep", tam, ra, CACHE + "/ca_%d.wav" % os.getpid(), "0", "%.4f" % D, "0"], check=True)
        else: os.replace(tam, ra)
        return print("Đã xuất", ra, "%.1f giây" % D)
    ts = []
    for c in kb["canh"]:
        a, b = c["t"], c["den"]; ts += [a + .02, (a + b) / 2, b - .15] if b - a > 1.2 else [(a + b) / 2]
    for g in kb.get("chu", []):
        if g["den"] - g["t"] > .5 and "sub" not in g and "doi" not in g: ts.append(g["den"] - .12)
    ts = sorted(set(round(t, 2) for t in ts)); ts = [t for j, t in enumerate(ts) if j == 0 or t - ts[j - 1] > .12]; w = 180; h = 320; cot = 8; o = Image.new("RGB", (cot * (w + 6), -(-len(ts) // cot) * (h + 26)), "white"); d = ImageDraw.Draw(o)
    for i, t in enumerate(ts):
        x, y = i % cot * (w + 6), i // cot * (h + 26); k = khung(L, t, 540); q = ImageDraw.Draw(k, "RGBA")
        q.rectangle((0, 0, 52, 960), fill=(255, 0, 0, 70)); q.rectangle((488, 0, 540, 960), fill=(255, 0, 0, 70))   # hai mép TikTok cắt
        o.paste(k.resize((w, h), Image.LANCZOS), (x, y + 22)); d.text((x + 2, y + 2), "%.2f" % t, font=font(F_KHOA, 15), fill="black")
    o.save(ra); print("Đã xuất", ra, len(ts), "khung (dải đỏ là phần TikTok cắt)")


# ---------- soát ----------
def giat(L):
    """Chốt chống giật: CapCut chạy giật khi keyframe dày hoặc ảnh chuyển động bằng keyframe."""
    e = []
    for l in L:
        for k, q in l.kf.items():
            # cú nhấn zoom khung người (nhan_zoom) có 2 hoặc 4 keyframe theo thiết kế; mọi lớp khác vẫn giữ mức chặt
            td = 4 if getattr(l, "nhan", False) else 3 if k == "a" else 2
            if len(q) > td: e.append("GIẬT: %s ở %.2f có %d keyframe '%s', tối đa %d" % (l.ten, l.t0, len(q), k, td))
            if l.loai == "anh" and k != "a" and len(set(v for _, v in q)) > 1: e.append("GIẬT: ảnh %s ở %.2f chuyển động bằng keyframe '%s', phải dựng thành clip (Mov)" % (l.ten, l.t0, k))
    return e


def kiem(kb):
    C, G = kb["canh"], kb.get("chu", []); loi, nhac = [], []; D = dai(kb); d = [c["den"] - c["t"] for c in C]; L = cac_lop(kb)
    for a, b in zip(C, C[1:]):
        if abs(a["den"] - b["t"]) > .02: loi.append("Cảnh hở hoặc chồng ở %.2f / %.2f" % (a["den"], b["t"]))
    if C[0]["t"] > 0: loi.append("Khung 0 trống")
    for c, x in zip(C, d):
        if x > (9 if kb.get("tro_chuyen") else 6.5): nhac.append("Cảnh %.1f dài %.1f giây: cần đổi hình, phóng máy hoặc thêm lớp" % (c["t"], x))
        if x < .4: nhac.append("Cảnh %.1f chỉ %.2f giây" % (c["t"], x))
    md = statistics.median(d)
    if md > 2.9 and not kb.get("tro_chuyen"): nhac.append("Trung vị cảnh %.1f giây, chậm hơn kiểu mẫu (1,05 đến 2,9)" % md)
    if sum(1 for c in C if c["t"] < 5) < 2: nhac.append("5 giây đầu chưa đổi hình lần nào")
    K = sorted((g for g in G if "khoa" in g), key=lambda g: g["t"])
    if not any(("doi" in g or "nhan" in g) and g["t"] <= 1 for g in G) and (not K or K[0]["t"] > 3.5): nhac.append("3,5 giây đầu chưa có từ khoá lớn")
    for g in K:
        if len(g["khoa"].split()) > 4: nhac.append("Từ khoá dài quá 4 chữ: %s" % g["khoa"])
    n = sum(c.get("chuyen") == "loe" for c in C)
    if n > max(1, D / 8): nhac.append("%d cú loé trong %.0f giây, kiểu mẫu nhiều nhất là 4 cú mỗi video" % (n, D))
    if not any("?" in (g.get("sub", "") + g.get("khoa", "") + g.get("phu", "") + " ".join(g.get("cot", []) + g.get("doi", []))) for g in G if g["den"] > D - 7): nhac.append("7 giây cuối chưa có câu hỏi cho người xem")
    for l in L:
        if l.loai != "chu": continue
        if l.loai == "chu": w, h = rong(l.chu, l.font, l.co), l.co * 1.1
        else: b = l.anh.getbbox(); w, h = b[2] - b[0], b[3] - b[1]
        ng = l.co * .1 if l.nghieng else 0; q = l.chu or "viên nhãn"
        if l.cx - w / 2 - ng < LE - 1 or l.cx + w / 2 + ng > PHAI + 1: loi.append("Tràn lề ngang ở %.2f: %s (x %.0f đến %.0f)" % (l.t0, q, l.cx - w / 2 - ng, l.cx + w / 2 + ng))
        if l.cy - h / 2 < TREN or l.cy + h / 2 > DUOI: loi.append("Tràn lề dọc ở %.2f: %s (y %.0f)" % (l.t0, q, l.cy))
    loi += giat(L)
    T = [l for l in L if l.loai == "chu"]
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            if min(a.t1, b.t1) - max(a.t0, b.t0) > .05 and abs(a.cy - b.cy) < (a.co + b.co) * .42 and abs(a.cx - b.cx) < (rong(a.chu, a.font, a.co) + rong(b.chu, b.font, b.co)) / 2:
                loi.append("Chữ đè nhau ở %.2f: '%s' và '%s'" % (max(a.t0, b.t0), a.chu, b.chu))
    print("%d cảnh, %.1f giây, trung bình %.2f, trung vị %.2f, dài nhất %.1f, %d từ khoá, %d cú loé" % (len(C), D, D / len(C), md, max(d), len(K), n))
    for x in loi: print("LỖI  ", x)
    for x in nhac: print("NHẮC ", x)
    if not loi and not nhac: print("Đạt")
    return not loi


# ---------- tiếng động tự tổng hợp ----------
def tieng():
    d = ROOT + "/assets/tieng/"; sr = 44100; r = np.random.default_rng(7)
    def loc(x, k): X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(X * k(f), len(x))
    def ghi(n, x, dinh=.5):
        x = x / np.abs(x).max() * dinh; w = wave.open(d + n + ".wav", "wb"); w.setparams((1, 2, sr, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes()); w.close()
    t = np.arange(int(.38 * sr)) / sr; e = np.sin(np.pi * t / .38) ** 2; n = r.normal(size=len(t))
    ghi("vut", loc(n, lambda f: np.exp(-((f - 900) / 700) ** 2)) * e * (1 - t / .5) + loc(n, lambda f: np.exp(-((f - 3500) / 1800) ** 2)) * e * t)
    t = np.arange(int(.12 * sr)) / sr; ghi("bup", np.sin(2 * np.pi * (420 * t + 2600 * t ** 2)) * np.exp(-t * 38))
    t = np.arange(int(.16 * sr)) / sr; n = loc(r.normal(size=len(t)), lambda f: (f > 1800) * (f < 9000)); ghi("tach_may_anh", n * (np.exp(-t * 160) + .7 * (t > .07) * np.exp(-np.clip(t - .07, 0, 1) * 130)))
    t = np.arange(int(.5 * sr)) / sr; n = r.normal(size=len(t)); ghi("loe_sang", loc(n, lambda f: np.exp(-((f - 5200) / 2600) ** 2)) * np.where(t < .1, t / .1, np.exp(-(t - .1) * 9)), .35)


# ---------- ghi CapCut ----------
def dung(kb, da, out, write, co_tieng):
    sys.path.insert(0, HERE); from capcut_lib import Draft, U, SEC, x_of_px, y_of_px; import copy
    if write and subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0: raise SystemExit("CapCut đang mở. Cmd + Q rồi chạy lại.")
    D = Draft(da, ROOT + "/assets/template_draft"); L = cac_lop(kb); xau = giat(L); us = lambda s: int(round(s * 30)) * SEC // 30
    if xau and write: raise SystemExit("Không ghi vì sẽ giật:\n" + "\n".join(xau[:12]))
    # chạy thử thì để ảnh ở cache, ghi thật mới chép vào media/ của dự án
    if not D.d["tracks"]:                                  # dự án trống: đặt khung dọc
        D.d["canvas_config"].update(ratio="9:16", width=W, height=H); D.d["fps"] = 30.0
    P0 = D.P
    if not write: D.P = CACHE + "/thu/"
    kho = CACHE + "/lop/"; os.makedirs(kho, exist_ok=True); dem = {}; tr = {}
    cu = [t for t in D.d["tracks"] if str(t.get("name", "")).startswith("XF ")]
    if cu: D.d["tracks"] = [t for t in D.d["tracks"] if t not in cu]; print("Thay %d track XF của lần trước" % len(cu))
    def xep(tang, typ, sg):
        a = sg["target_timerange"]["start"]; b = a + sg["target_timerange"]["duration"]
        for j, q in enumerate(tr.setdefault((tang, typ), [])):
            if all(b <= z["target_timerange"]["start"] or a >= z["target_timerange"]["start"] + z["target_timerange"]["duration"] for z in q): q.append(sg); return
        tr[(tang, typ)].append([sg])
    for l in L:
        t0, t1 = us(max(0, l.t0)), us(l.t1); lech = max(0, -l.t0); x, y = x_of_px(l.cx), y_of_px(l.cy)
        if t1 <= t0 or l.loai == "cho": continue
        if l.loai == "chu":
            if PX.get(l.font) == 6.2: y = y_of_px(l.cy + .06 * l.co)   # CapCut vẽ font này cao hơn Pillow 6% cỡ chữ (đo trên ảnh bìa thật)
            px = l.co; size = px / PX.get(l.font, 5.0)
            sg = D.text([l.chu], size, x, y, t0, t1, align=1, colors={a: [v / 255 for v in b] for a, b in l.doan.items()} if l.doan else {l.chu: [v / 255 for v in l.mau]}, font_path=l.font, render_index=14000 + l.tang)
            m = D.M["texts"][-1]; c = json.loads(m["content"]); m["fixed_width"] = m["fixed_height"] = -1.0; m["background_alpha"] = 0.0; m["background_style"] = 0
            for z in c["styles"]:
                sg_t = l.sang and min(z["fill"]["content"]["solid"]["color"]) > .99
                bo = {"alpha": 1.0, "color": [1.0, 1.0, 1.0] if sg_t else [0.0, 0.0, 0.0]}
                z["shadows"] = [{"alpha": SANG if sg_t else BONG, "angle": -90.0, "content": {"render_type": "solid", "solid": bo}, "diffuse": .08, "distance": 0.0 if sg_t else 3.0, "feather": .5}]
                if l.phang: z.pop("shadows")
                z.pop("italic", None); z.pop("strokes", None); z.pop("effectStyle", None)
                if l.nghieng: z["italic"] = True
            m["italic_degree"] = 10 if l.nghieng else 0; m["content"] = json.dumps(c, ensure_ascii=False)
        elif l.loai == "mov": l.file = l.ghi(); sg = video(D, l, t0, t1, us, copy, U)
        elif l.loai == "video":
            sg = video(D, l, t0, t1, us, copy, U)
            if l.tinh != 1: sg["clip"]["scale"] = {k: v * l.tinh for k, v in sg["clip"]["scale"].items()}; sg["clip"]["transform"] = {"x": x, "y": y}
        else:
            b = l.anh.tobytes(); h = hashlib.md5(b).hexdigest()[:10]; p = kho + "xf_%s_%s.png" % (l.ten, h)
            if not os.path.exists(p): l.anh.save(p)
            sg = D.photo(p, t0, t1, x, y, render_index=11000 + l.tang)
        if "sx" in l.kf: sg["uniform_scale"] = {"on": False, "value": 1.0}
        for k, prop, fn in (("sx", ("KFTypeScaleX",), lambda v: v), ("sy", ("KFTypeScaleY",), lambda v: v), ("s", ("KFTypeScaleX", "KFTypeScaleY"), lambda v: v), ("x", ("KFTypePositionX",), x_of_px), ("y", ("KFTypePositionY",), lambda v: y_of_px(v + (.06 * l.co if l.loai == "chu" and PX.get(l.font) == 6.2 else 0))), ("a", ("KFTypeAlpha",), lambda v: v)):
            q = l.kf.get(k)
            if k == "a" and q and l.loai == "chu":          # CapCut bỏ qua khung khoá độ mờ của chữ: dùng hiệu ứng vào "Rõ dần" có sẵn
                if q[0][1] == 0: D.text_fade_in(sg, int(q[-1][0] * SEC))
                continue
            if not q or len(set(v for _, v in q)) == 1 and q[0][1] == {"s": 1, "a": 1}.get(k): continue
            for pr in prop: D.set_kf(sg, pr, [(max(0, int((o - lech) * SEC)), fn(v)) for o, v in q])
        dem[l.loai] = dem.get(l.loai, 0) + 1; xep(l.tang, "text" if l.loai == "chu" else "video", sg)
    for (tang, typ) in sorted(tr):
        for j, q in enumerate(tr[(tang, typ)]):
            q.sort(key=lambda z: z["target_timerange"]["start"])
            for z in q: z["track_render_index"] = 0 if tang < 0 else 30 + tang * 4 + j
            D.add_track(typ, q, "XF %d.%d" % (tang, j))
    if co_tieng:
        if not os.path.exists(ROOT + "/assets/tieng/vut.wav"): tieng()
        ev = [(c["t"] - .1, "loe_sang") for c in kb["canh"] if c.get("chuyen") == "loe"] + [(c["t"], c["tieng"]) for c in kb["canh"] if c.get("tieng")]
        ev += [(l.t0, {"khoa": "vut", "vien": "bup"}[l.ten]) for l in L if l.ten == "vien" or l.ten == "khoa" and "x" in l.kf]; hang = []
        for t, n in sorted(ev):
            w = wave.open(ROOT + "/assets/tieng/%s.wav" % n); du = w.getnframes() / w.getframerate(); s = D.music(ROOT + "/assets/tieng/%s.wav" % n, n, int(du * SEC), us(max(0, t)), us(max(0, t)) + int(du * SEC), volume=kb.get("am_tieng_dong", .25))
            for q in hang:
                if q[-1]["target_timerange"]["start"] + q[-1]["target_timerange"]["duration"] <= s["target_timerange"]["start"]: q.append(s); break
            else: hang.append([s])
        for j, q in enumerate(hang): D.add_track("audio", q, "XF tieng %d" % j)
        dem["tiếng động"] = len(ev)
    D.d["duration"] = max([us(dai(kb))] + [z["target_timerange"]["start"] + z["target_timerange"]["duration"] for t in D.d["tracks"] for z in t["segments"]]); D.P = P0
    if write: r = D.save(backup_dir=P0 + "skill_backups")
    else: r = D.save(out_path=out or "xf_thu.json")
    print("Đã ghi" if write else "Chạy thử, chưa đụng dự án:", *r, "\nLớp:", dem)
    ch = [c for c in kb["canh"] if c.get("loai") in ("nguoi", "clip") and not c.get("file") and "loi" not in c]
    if ch: print("Để trống %d cảnh quay chưa có file (dùng clip sẵn trong dự án): %s" % (len(ch), ", ".join("%.1f" % c["t"] for c in ch)))


def video(D, l, t0, t1, us, copy, U):
    import shutil
    os.makedirs(D.P + "media", exist_ok=True); dst = D.P + "media/" + os.path.basename(l.file)
    if not os.path.exists(dst): shutil.copy(l.file, dst)
    khung_video(l.file, l.tu); w, h, du = map(float, subprocess.run([CACHE + "/grab", l.file, "-"], capture_output=True, text=True, check=True).stdout.split())
    if l.tu + (t1 - t0) / 1e6 > du + .05: raise SystemExit("%s chỉ dài %.1f giây, cảnh cần tới giây %.1f" % (l.file, du, l.tu + (t1 - t0) / 1e6))
    m = copy.deepcopy(D.tmpl_photo); m.update(id=U(), type="video", path=dst, material_name=os.path.basename(dst), has_audio=l.tieng > 0, width=int(w), height=int(h), duration=int(du * 1e6)); D.M["videos"].append(m); D.vm[m["id"]] = m
    s = copy.deepcopy(D.tmpl_photo_seg); s["id"] = U(); s["material_id"] = m["id"]; D.clone_refs(s, D.M3)
    fit = max(W / w, H / h) / min(W / w, H / h)
    s["target_timerange"] = {"start": t0, "duration": t1 - t0}; s["source_timerange"] = {"start": int(l.tu * 1e6), "duration": t1 - t0}
    s["clip"]["scale"] = {"x": fit, "y": fit}; s["clip"]["transform"] = {"x": 0.0, "y": 0.0}; s["render_index"] = 11000; s["keyframe_refs"] = []; s["common_keyframes"] = []; s["volume"] = l.tieng
    if l.tieng: s["last_nonzero_volume"] = 1.0
    if l.tang < 0: s["render_index"] = 0
    if fit > 1.001 and "s" in l.kf: l.kf = dict(l.kf, s=[(o, v * fit) for o, v in l.kf["s"]])
    return s


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("lenh", choices=["kiem", "xem", "dung", "tieng"]); a.add_argument("kb", nargs="?"); a.add_argument("du_an", nargs="?")
    a.add_argument("--ra", default="bang_xem.png"); a.add_argument("--out"); a.add_argument("--write", action="store_true"); a.add_argument("--tieng", action="store_true"); z = a.parse_args()
    if z.lenh == "tieng": tieng(); sys.exit()
    kb = doc(z.kb)
    if z.lenh == "kiem": sys.exit(0 if kiem(kb) else 1)
    if z.lenh == "xem": xem(kb, z.ra)
    if z.lenh == "dung": dung(kb, z.du_an, z.out, z.write, z.tieng)
