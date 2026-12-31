#!/usr/bin/env python3
"""Nhân bản một dự án CapCut rồi đăng ký vào danh sách dự án.
  python3 nhan_ban.py "<dự án gốc>" "<tên bản sao>"
CapCut phải tắt. Không ghi đè dự án trùng tên. Danh sách dự án được sao lưu trước khi sửa."""
import copy, glob, json, os, shutil, subprocess, sys, time, uuid
R = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft")
def main(goc, moi):
    if subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0: raise SystemExit("CapCut đang mở. Cmd + Q rồi chạy lại.")
    A, B, f = R + "/" + goc, R + "/" + moi, R + "/root_meta_info.json"; r = json.load(open(f))
    if os.path.exists(B) or any(e["draft_name"] == moi for e in r["all_draft_store"]): raise SystemExit("Đã có dự án tên này, không ghi đè")
    e = copy.deepcopy(next(e for e in r["all_draft_store"] if e["draft_name"] == goc))
    subprocess.run(["cp", "-Rc", A, B], check=True); i = str(uuid.uuid4()).upper(); t = int(time.time() * 1e6)
    m = json.load(open(B + "/draft_meta_info.json")); m.update(draft_name=moi, draft_id=i, draft_fold_path=B, tm_draft_create=t, tm_draft_modified=t)
    json.dump(m, open(B + "/draft_meta_info.json", "w"), ensure_ascii=False)
    # vật liệu ghi đường dẫn tuyệt đối về dự án gốc: đổi sang bản sao để hai dự án độc lập
    doi = lambda o: {k: doi(v) for k, v in o.items()} if isinstance(o, dict) else [doi(v) for v in o] if isinstance(o, list) else B + o[len(A):] if isinstance(o, str) and o.startswith(A + "/") else o
    for q in [B + "/draft_info.json"] + glob.glob(glob.escape(B) + "/Timelines/*/draft_info.json"): x = doi(json.load(open(q))); json.dump(x, open(q, "w"), ensure_ascii=False)
    for k, v in list(e.items()):
        if isinstance(v, str) and v.startswith(A + "/"): e[k] = B + v[len(A):]
    e.update(draft_name=moi, draft_id=i, draft_fold_path=B, tm_draft_create=t, tm_draft_modified=t)
    os.makedirs(B + "/skill_backups", exist_ok=True); shutil.copy2(f, B + "/skill_backups/root_meta_info_truoc_%d.json" % (t // 1000000))
    r["all_draft_store"].insert(0, e)
    if isinstance(r.get("draft_ids"), int): r["draft_ids"] += 1
    json.dump(r, open(f + ".moi", "w"), ensure_ascii=False); os.replace(f + ".moi", f); print("Đã nhân bản", goc, "thành", moi)
if __name__ == "__main__": main(*sys.argv[1:3])
