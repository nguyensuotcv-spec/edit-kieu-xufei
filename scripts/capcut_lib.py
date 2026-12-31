#!/usr/bin/env python3
"""capcut_lib - small helper library to edit a CapCut (Lemon8/CapCut overseas) draft by code.

Why this exists: CapCut stores a project as JSON (draft_info.json). Every photo, text, audio and
keyframe is a JSON object; building them from scratch is fragile because each segment points to
a pile of helper materials (speeds, canvases, loudnesses...). The robust trick used here is to
CLONE a real segment made by CapCut itself (a "template project") and only change what differs.

Units: times are microseconds (SEC = 1_000_000). Segment clip.transform x/y are in HALF canvas
units (x=+1 is the right edge, y=+1 is the TOP edge, y=-1 the bottom edge). Canvas 1080x1920.
"""
import json, copy, uuid, os, shutil, subprocess, glob, time

SEC = 1_000_000
W, H = 1080, 1920
LIME = [0.8705882430, 0.9490196109, 0.4039215744]      # brand lime  ~ #DEF267
WHITE = [1.0, 1.0, 1.0]
U = lambda: str(uuid.uuid4()).upper()
EMPTY_MATTING = {'flag': 0, 'path': '', 'interactiveTime': [], 'has_use_quick_brush': False, 'strokes': [],
                 'has_use_quick_eraser': False, 'expansion': 0, 'feather': 0, 'reverse': False,
                 'custom_matting_id': '', 'enable_matting_stroke': False, 'is_clould': False,
                 'mask_video_path': '', 'cloud_product_fps': 0.0, 'usage': ''}


def capcut_running():
    return subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0


def y_of_px(top_px, canvas_h=H):
    """pixel from the top of the canvas -> transform.y (centre of an object at that pixel)."""
    return (canvas_h / 2 - top_px) / (canvas_h / 2)


def x_of_px(left_px, canvas_w=W):
    return (left_px - canvas_w / 2) / (canvas_w / 2)


class Draft:
    """Open <proj>/draft_info.json for editing. template_dir = ANY other CapCut draft folder that
    contains at least one photo, one text, one music track (see references/ for how to make it)."""

    def __init__(self, proj_dir, template_dir=None, src_json=None):
        self.P = proj_dir.rstrip("/") + "/"
        self.d = json.load(open(src_json or self.P + "draft_info.json"))
        self.M = self.d["materials"]
        self.t3 = None
        if template_dir:
            self.t3 = json.loads(open(template_dir.rstrip("/") + "/draft_info.json").read().replace("@HOME@", os.path.expanduser("~")))
            self.M3 = self.t3["materials"]
            self._find_templates()
        self.tx = {x["id"]: x for x in self.M["texts"]}
        self.vm = {v["id"]: v for v in self.M["videos"]}

    # ---------- templates ----------
    def _find_templates(self):
        M3 = self.M3
        self.tmpl_photo = [v for v in M3["videos"] if v["type"] == "photo"][0]
        self.tmpl_photo_seg = [s for t in self.t3["tracks"] if t["type"] == "video" for s in t["segments"]
                               if s["material_id"] == self.tmpl_photo["id"]][0]
        tt = [t for t in self.t3["tracks"] if t["type"] == "text"][0]
        self.tmpl_text_seg = tt["segments"][0]
        self.tmpl_text = [x for x in M3["texts"] if x["id"] == self.tmpl_text_seg["material_id"]][0]
        if M3["audios"]:
            self.tmpl_audio = M3["audios"][0]
            self.tmpl_audio_seg = [s for t in self.t3["tracks"] if t["type"] == "audio" for s in t["segments"]
                                   if s["material_id"] == self.tmpl_audio["id"]][0]

    # ---------- plumbing ----------
    def find(self, Mx, i):
        for k, v in Mx.items():
            if isinstance(v, list):
                for x in v:
                    if isinstance(x, dict) and x.get("id") == i:
                        return k, x

    def clone_refs(self, seg, Msrc):
        """Give the new segment its own copies of speeds/canvases/etc. (shared ones break CapCut)."""
        new = []
        for r in seg["extra_material_refs"]:
            hit = self.find(Msrc, r) or self.find(self.M, r)
            if not hit:
                continue
            k, x = hit
            x = copy.deepcopy(x); x["id"] = U()
            self.M.setdefault(k, []).append(x); new.append(x["id"])
        seg["extra_material_refs"] = new

    def add_track(self, typ, segs, name=""):
        t = {"id": U(), "type": typ, "segments": segs, "flag": 0, "attribute": 0,
             "name": name, "is_default_name": not name}
        self.d["tracks"].append(t)
        return t

    # ---------- keyframes ----------
    @staticmethod
    def _kf(prop, pts):
        return {"id": U(), "material_id": "", "property_type": prop, "keyframe_list": [
            {"id": U(), "curveType": "Line", "time_offset": int(t), "left_control": {"x": 0.0, "y": 0.0},
             "right_control": {"x": 0.0, "y": 0.0}, "values": [v], "string_value": "", "graphID": ""} for t, v in pts]}

    def set_kf(self, seg, prop, pts):
        """prop: KFTypeScaleX/ScaleY/PositionX/PositionY/Alpha; pts=[(offset_us, value),...] (max 2-3).
        NOTE: KFTypeAlpha works for photos/videos but is ignored for text -> use text_fade_in()."""
        seg["common_keyframes"] = [c for c in seg["common_keyframes"] if c["property_type"] != prop]
        seg["common_keyframes"].append(self._kf(prop, pts))

    # ---------- photo ----------
    def photo(self, path, t0, t1, x=0.0, y=0.0, scale=1.0, render_index=11000, track_render_index=1):
        os.makedirs(self.P + "media", exist_ok=True)
        dst = self.P + "media/" + os.path.basename(path)
        if os.path.abspath(path) != os.path.abspath(dst):
            shutil.copy(path, dst)
        from PIL import Image
        w, h = Image.open(dst).size
        m = copy.deepcopy(self.tmpl_photo); m["id"] = U(); m["matting"] = copy.deepcopy(EMPTY_MATTING)
        m["path"] = dst; m["material_name"] = os.path.basename(path); m["width"] = w; m["height"] = h
        self.M["videos"].append(m); self.vm[m["id"]] = m
        s = copy.deepcopy(self.tmpl_photo_seg); s["id"] = U(); s["material_id"] = m["id"]
        self.clone_refs(s, self.M3)
        s["target_timerange"] = {"start": int(t0), "duration": int(t1 - t0)}
        s["source_timerange"] = {"start": 0, "duration": int(t1 - t0)}
        s["clip"]["scale"] = {"x": scale, "y": scale}; s["clip"]["transform"] = {"x": x, "y": y}
        s["render_index"] = render_index; s["track_render_index"] = track_render_index
        s["keyframe_refs"] = []; s["common_keyframes"] = []
        s["_h"] = h
        return s

    def ken_burns(self, seg, zoom_in=True, panel=False, zoom=0.18, drift=0.05, drift_dir=1, speed=1.0):
        """Slow push/pull. panel=True keeps the panel's BOTTOM edge fixed (grows upward only) so
        the red divider line never reveals a gap. Full-screen images also drift sideways a bit."""
        du = seg["target_timerange"]["duration"]
        h = seg.get("_h", 1920)
        if panel:
            ds = 0.12 * speed
            a0, a1 = (1.0, 1 + ds) if zoom_in else (1 + ds, 1.0)
            y0 = seg["clip"]["transform"]["y"]; dy = (h / 2 * ds) / (H / 2)
            self.set_kf(seg, "KFTypeScaleX", [(0, a0), (du, a1)]); self.set_kf(seg, "KFTypeScaleY", [(0, a0), (du, a1)])
            self.set_kf(seg, "KFTypePositionY", [(0, y0 if zoom_in else y0 + dy), (du, y0 + dy if zoom_in else y0)])
        else:
            zoom *= speed; drift *= speed
            a0, a1 = (1.0, 1 + zoom) if zoom_in else (1 + zoom, 1.0)
            self.set_kf(seg, "KFTypeScaleX", [(0, a0), (du, a1)]); self.set_kf(seg, "KFTypeScaleY", [(0, a0), (du, a1)])
            px = drift * drift_dir
            self.set_kf(seg, "KFTypePositionX", [(0, 0.0), (du, px)] if zoom_in else [(0, px), (du, 0.0)])

    def crossfade_chain(self, segs, xf=0.4 * SEC):
        """Each image starts xf earlier and fades in (Alpha 0->1) over the previous one = dissolve.
        One track per image (a track can't hold overlapping segments)."""
        segs.sort(key=lambda s: s["target_timerange"]["start"])
        for i, sg in enumerate(segs):
            if i > 0:
                st = sg["target_timerange"]["start"]; du = sg["target_timerange"]["duration"]
                sg["target_timerange"] = {"start": int(st - xf), "duration": int(du + xf)}
                sg["source_timerange"] = {"start": 0, "duration": int(du + xf)}
                self.set_kf(sg, "KFTypeAlpha", [(0, 0.0), (xf, 1.0)])
            sg["render_index"] = 11000 + i; sg["track_render_index"] = 1 + i
        return segs

    # ---------- text ----------
    def text(self, lines, size, x, y, t0, t1, align=1, colors=None, alpha=1.0, spacing=None,
             bg_alpha=None, tmpl=None, track_render_index=22, render_index=14000,
             font_path=None, scale=1.0, shadow=False):
        """colors={'substring':[r,g,b]} -> highlight; everything else white. size = CapCut font size
        (px per size unit depends on the font - see assets/brand/brand.json). align 0 left 1 centre.
        font_path: absolute .ttf/.otf (brand fonts); scale: segment scale (labels use 0.5262); shadow: soft black drop shadow."""
        sg, mt = copy.deepcopy(tmpl[0] if tmpl else self.tmpl_text_seg), copy.deepcopy(tmpl[1] if tmpl else self.tmpl_text)
        mt["id"] = U(); c = json.loads(mt["content"]); base = c["styles"][0]
        text = "\n".join(lines); styles = []; pos = 0
        marks = sorted((text.index(k), text.index(k) + len(k), v) for k, v in (colors or {}).items())

        def st(a, b, col):
            z = copy.deepcopy(base); z["range"] = [a, b]; z["size"] = size
            z["fill"] = {"content": {"render_type": "solid", "solid": {"color": col[:3]}}}; styles.append(z)
        for a, b, col in marks:
            if a > pos: st(pos, a, WHITE)
            st(a, b, col); pos = b
        if pos < len(text): st(pos, len(text), WHITE)
        for z in styles:
            if font_path: z["font"] = {"id": "", "path": font_path}
            if shadow:
                z["shadows"] = [{"alpha": 0.65, "angle": -45.0, "content": {"render_type": "solid", "solid": {"alpha": 1.0, "color": [0.0, 0.0, 0.0]}},
                                 "diffuse": 0.0, "distance": 8.0, "feather": 0.15}]
        if font_path: mt["font_path"] = font_path
        c["text"] = text; c["styles"] = styles
        mt["content"] = json.dumps(c, ensure_ascii=False); mt["font_size"] = size; mt["alignment"] = align
        if spacing is not None: mt["line_spacing"] = spacing
        if bg_alpha is not None: mt["background_alpha"] = bg_alpha; mt["background_color"] = "#000000"
        self.M["texts"].append(mt); self.tx[mt["id"]] = mt
        sg["id"] = U(); sg["material_id"] = mt["id"]; sg["extra_material_refs"] = []
        sg["common_keyframes"] = []; sg["keyframe_refs"] = []
        sg["target_timerange"] = {"start": int(t0), "duration": int(t1 - t0)}
        sg["clip"]["transform"] = {"x": x, "y": y}; sg["clip"]["scale"] = {"x": scale, "y": scale}; sg["clip"]["alpha"] = alpha
        sg["render_index"] = render_index; sg["track_render_index"] = track_render_index
        return sg

    def text_fade_in(self, seg, duration_us, resource_id="6724916044072227332"):
        """Native text 'In' animation 'Ro dan' (fade in). Needed because Alpha keyframes do nothing on text.
        Clones an existing 'In' animation record from the draft when there is one, otherwise builds it from a
        built-in copy. If seg already has the animation, only its duration changes."""
        MA = self.M["material_animations"]; byid = {a["id"]: a for a in MA}
        for r in seg["extra_material_refs"]:
            a = byid.get(r)
            if a:
                for an in a["animations"]:
                    if an.get("type") == "in":
                        an["duration"] = int(duration_us); return True
        src = None
        for a in MA:
            if any(an.get("type") == "in" and str(an.get("resource_id")) == resource_id for an in a["animations"]):
                src = a; break
        if not src:
            # fallback: built-in copy of the 'Ro dan' animation record (CapCut re-downloads the effect by resource_id)
            cache = glob.glob(os.path.expanduser("~/Library/Containers/com.lemon.lvoverseas/Data/Movies/CapCut/User Data/Cache/effect/%s/*" % resource_id))
            src = {"id": U(), "type": "sticker_animation", "animations": [{
                "id": resource_id, "type": "in", "start": 0, "duration": int(duration_us),
                "path": cache[0] if cache else "", "platform": "all", "resource_id": resource_id,
                "third_resource_id": resource_id, "source_platform": 1, "name": "R\u00f5 d\u1ea7n", "category_id": "ruchang",
                "category_name": "text", "panel": "", "material_type": "sticker", "anim_adjust_params": None, "request_id": ""}],
                "multi_language_current": "none"}
        n = copy.deepcopy(src); n["id"] = U()
        for an in n["animations"]:
            if an.get("type") == "in": an["duration"] = int(duration_us)
        MA.append(n); seg["extra_material_refs"].append(n["id"]); return True

    # ---------- audio ----------
    def music(self, path, name, duration_us, t0, t1, volume=0.12):
        os.makedirs(self.P + "media", exist_ok=True)
        dst = self.P + "media/" + os.path.basename(path)
        if os.path.abspath(path) != os.path.abspath(dst): shutil.copy(path, dst)
        am = copy.deepcopy(self.tmpl_audio); am["id"] = U(); am["type"] = "music"; am["name"] = name
        am["path"] = dst; am["duration"] = int(duration_us); self.M["audios"].append(am)
        s = copy.deepcopy(self.tmpl_audio_seg); s["id"] = U(); s["material_id"] = am["id"]
        self.clone_refs(s, self.M3)
        s["source_timerange"] = {"start": 0, "duration": int(t1 - t0)}
        s["target_timerange"] = {"start": int(t0), "duration": int(t1 - t0)}
        s["volume"] = volume; s["last_nonzero_volume"] = volume; s["keyframe_refs"] = []; s["common_keyframes"] = []
        return s

    # ---------- save ----------
    def save(self, out_path=None, backup_dir=None, force=False):
        """Writes draft_info.json AND Timelines/*/draft_info.json (CapCut reads both; they must match).
        Refuses while CapCut is running: CapCut rewrites the draft on exit and would overwrite you."""
        for t in self.d["tracks"]:
            for s in t["segments"]:
                s.pop("_h", None)
        out = json.dumps(self.d, ensure_ascii=False, separators=(",", ":")); json.loads(out)
        if out_path:
            open(out_path, "w").write(out); return [out_path]
        if capcut_running() and not force:
            raise RuntimeError("CapCut is open - quit it (Cmd+Q) first, otherwise it overwrites this edit.")
        if backup_dir:
            os.makedirs(backup_dir, exist_ok=True)
            shutil.copy(self.P + "draft_info.json", os.path.join(backup_dir, "draft_before_%d.json" % time.time()))
        targets = [self.P + "draft_info.json"] + glob.glob(self.P + "Timelines/*/draft_info.json")
        for p in targets: open(p, "w").write(out)
        return targets
