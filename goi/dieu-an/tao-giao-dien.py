# -*- coding: utf-8 -*-
"""Dieu An - tao giao dien xem nhung gi Dieu An hoc duoc moi ngay. Khong ton token.

Doc bai-hoc-chung.md + chi-tiet/*.md + nhat-ky.md, chup anh trang thai luat vao
lich-su/<ngay>.json, so voi lan chup gan nhat cua NGAY TRUOC de biet hom nay:
  moi (luat moi), nhac (so lan × tang), bo (luat bi xoa/chuyen).
Ghi ra GIAO_DIEN (HTML tu chua, mo bang trinh duyet).

Chay: python -I tao-giao-dien.py
"""
import json, os, re, sys, glob, datetime, html, difflib

sys.stdout.reconfigure(encoding="utf-8")
GOC = os.path.dirname(os.path.abspath(__file__))
LICH_SU = os.path.join(GOC, "lich-su")
GIAO_DIEN = os.environ.get("DIEU_AN_GIAO_DIEN") or os.path.join(GOC, "giao-dien.html")

RE_TAG = re.compile(r"\s*\[×\s*(\d+)(?:\s*,\s*(\d{4}-\d{2}-\d{2}))?(?:\s*,\s*([^\]]+))?\]\s*$")
RE_NGAY = re.compile(r"(\d{4}-\d{2}-\d{2})")


def doc_kaizen():
    """Cac ngay Kaizen gan nhat (moi ngay 2 y), moi nhat truoc."""
    ra = []
    for p in sorted(glob.glob(os.path.join(GOC, "kaizen", "*.json")), reverse=True)[:30]:
        try:
            with open(p, encoding="utf-8") as f:
                k = json.load(f)
            if isinstance(k, dict) and isinstance(k.get("y"), list):
                ra.append(k)
        except Exception:
            pass
    return ra


def tu_duy_cua(nhan):
    """Kieu tu duy: 'nhanh' (lam nhanh hon), 'tiet-kiem' (tiet kiem han muc/token), 'khong-sai'."""
    n = (nhan or "").lower()
    if "không sai" in n or "khong sai" in n or "đúng" in n:
        return "khong-sai"
    if "tiết kiệm" in n or "tiet kiem" in n or "hạn mức" in n or "token" in n:
        return "tiet-kiem"
    if "nhanh" in n:
        return "nhanh"
    return ""


def loai_cua(nhan):
    """Nhom bai hoc: 'ban-chinh' (nguoi dung yeu cau cach khac) hoac 'tu-hoc' (Claude tu rut ra)."""
    n = (nhan or "").lower()
    if "tự học" in n or "tu hoc" in n:
        return "tu-hoc"
    if "bạn" in n or "chỉnh" in n or "yêu cầu" in n:
        return "ban-chinh"
    return ""


def doc(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def khoa(t):
    t = RE_TAG.sub("", t)
    t = re.sub(r"\s*\((?:vì|\d{4}-)[^)]*\)\s*$", "", t)
    t = re.sub(r"[`*\"“”]", "", t.lower())
    return re.sub(r"\s+", " ", t).strip()[:90]


def tach_luat(van_ban, nguon, chu_de_mac_dinh):
    luat, nhom, tieu_de = [], chu_de_mac_dinh, chu_de_mac_dinh
    for dong in van_ban.splitlines():
        s = dong.strip()
        if s.startswith("# "):
            tieu_de = s[2:].strip()
            nhom = tieu_de
        elif s.startswith("## "):
            nhom = s[3:].strip()
        elif s.startswith("- ") and not nhom.lower().startswith("mục lục"):
            t = s[2:].strip()
            m = RE_TAG.search(t)
            lan = int(m.group(1)) if m else 1
            ngay = (m.group(2) if m and m.group(2) else None) or (RE_NGAY.findall(t)[-1] if RE_NGAY.search(t) else "")
            them = (m.group(3) if m else "") or ""
            md = re.search(r"(\d{1,2})\s*/\s*10", them)
            diem = max(1, min(10, int(md.group(1)))) if md else 0
            luat.append({"k": khoa(t), "t": RE_TAG.sub("", t), "lan": lan, "ngay": ngay,
                         "loai": loai_cua(them), "tu_duy": tu_duy_cua(them), "diem": diem,
                         "nguon": nguon, "nhom": nhom})
    luat.sort(key=lambda r: -r["diem"])  # quan trong nhat len truoc (on dinh trong tung nhom)
    return luat, tieu_de


def main():
    hom_nay = datetime.date.today().isoformat()
    os.makedirs(LICH_SU, exist_ok=True)
    loi, _ = tach_luat(doc(os.path.join(GOC, "bai-hoc-chung.md")), "lõi", "Chung")
    chu_de, tat_ca = [], list(loi)
    for p in sorted(glob.glob(os.path.join(GOC, "chi-tiet", "*.md"))):
        ten = os.path.splitext(os.path.basename(p))[0]
        ds, td = tach_luat(doc(p), ten, ten)
        for r in ds:
            r["nhom"] = td
        chu_de.append({"ten": ten, "tieu_de": td, "luat": ds})
        tat_ca += ds
    anh = {r["k"]: {"t": r["t"], "lan": r["lan"], "nguon": r["nguon"], "ngay": r["ngay"], "loai": r["loai"], "tu_duy": r["tu_duy"], "diem": r["diem"]}
           for r in tat_ca}
    with open(os.path.join(LICH_SU, f"{hom_nay}.json"), "w", encoding="utf-8") as f:
        json.dump(anh, f, ensure_ascii=False)

    # Dung lai lich su: moi lan chay (anh chup) cho biet luat moi / nhac lai / bo.
    # Bai hoc duoc xep vao NGAY CUA DOAN CHAT (the [.., ngay]) neu ngay do nam trong khoang
    # lan chay nay phu trach; ngay bi lo lich se hien "hoc bu ngay X".
    cac_lan = sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(LICH_SU, "*.json")))
    the = {}
    def lay(n):
        return the.setdefault(n, {"ngay": n, "moi": [], "nhac": [], "bo": [], "chay": False, "dung_nen": False})
    truoc, lan_truoc = {}, None
    for n in cac_lan:
        try:
            with open(os.path.join(LICH_SU, f"{n}.json"), encoding="utf-8") as f:
                cur = json.load(f)
        except Exception:
            continue
        c = lay(n); c["chay"] = True; c["dung_nen"] = not truoc
        def ngay_hoc(v):
            d = v.get("ngay") or ""
            return d if (not c["dung_nen"] and lan_truoc and lan_truoc < d <= n) else n
        # Luat chi bi viet lai cau chu (giong >=80%) thi coi la luat cu, khong tinh moi/bo
        mat = [k for k in truoc if k not in cur]
        for k in [k for k in cur if k not in truoc]:
            gan = max(mat, key=lambda m: difflib.SequenceMatcher(None, k, m).ratio(), default=None)
            if gan and difflib.SequenceMatcher(None, k, gan).ratio() >= 0.8:
                truoc = dict(truoc); truoc[k] = truoc.pop(gan); mat.remove(gan)
        for k, v in cur.items():
            if k not in truoc:
                lay(ngay_hoc(v))["moi"].append(v | {"luc_hoc": n})
            elif v["lan"] > truoc[k]["lan"]:
                lay(ngay_hoc(v))["nhac"].append(v | {"truoc": truoc[k]["lan"], "luc_hoc": n})
        c["bo"] += [v for k, v in truoc.items() if k not in cur]
        truoc, lan_truoc = cur, n
    if cac_lan:  # them ngay khong chay (lo lich) tu lan dau den hom nay
        d = datetime.date.fromisoformat(cac_lan[0])
        while d.isoformat() <= hom_nay:
            lay(d.isoformat()); d += datetime.timedelta(days=1)
    theo_ngay = sorted(the.values(), key=lambda x: x["ngay"], reverse=True)[:60]  # kho du lieu gioi han 256KB
    # The cu lay nhom / tu duy / diem / cau chu moi nhat cua luat (anh chup cu co the chua co nhan)
    hien = {r["k"]: r for r in tat_ca}
    for c in theo_ngay:
        for ds in (c["moi"], c["nhac"]):
            for i, v in enumerate(ds):
                r = hien.get(khoa(v["t"]))
                if r:
                    ds[i] = v | {x: r[x] for x in ("t", "loai", "tu_duy", "diem", "nguon")}

    nhat_ky = [l.strip() for l in doc(os.path.join(GOC, "nhat-ky.md")).splitlines() if l.strip()]
    du_lieu = {
        "cap_nhat": datetime.datetime.now().strftime("%H:%M %d/%m/%Y"),
        "loi": loi, "chu_de": chu_de, "theo_ngay": theo_ngay, "nhat_ky": nhat_ky[::-1],
        "kaizen": doc_kaizen(),
        "hop_thu_cho": len([p for p in glob.glob(os.path.join(GOC, "hop-thu", "*.md"))
                            if not p.endswith("HUONG-DAN.md")]),
    }
    mau = doc(os.path.join(GOC, "giao-dien-mau.html"))
    chuoi = json.dumps(du_lieu, ensure_ascii=False)
    # File de day len kho du lieu cua trang tren claude.ai (ArtifactData update, tai lieu bang/hien-tai)
    with open(os.path.join(GOC, "du-lieu-trang.json"), "w", encoding="utf-8") as f:
        json.dump({"du_lieu": chuoi}, f, ensure_ascii=False)
    js = chuoi.replace("</", "<\\/")
    with open(GIAO_DIEN, "w", encoding="utf-8") as f:
        f.write(mau.replace("/*DU_LIEU*/null", js))
    print(GIAO_DIEN)
    print(f"loi={len(loi)} chi_tiet={len(tat_ca)-len(loi)} so_ngay={len(theo_ngay)}")


if __name__ == "__main__":
    main()
