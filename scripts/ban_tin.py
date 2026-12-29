#!/usr/bin/env python3
"""
Tạo "Bản tin chung cư sáng nay" + gợi ý content video.
Chạy tự động mỗi sáng bằng GitHub Actions (xem .github/workflows/deploy.yml).
Kết quả lưu vào src/data/ban-tin/YYYY-MM-DD.json
Nếu có biến môi trường ANTHROPIC_API_KEY, gợi ý content sẽ do Claude viết; nếu không, dùng mẫu có sẵn.
"""
import json, os, re, html, datetime, urllib.request, urllib.parse, email.utils
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "src/data/ban-tin")
VN = datetime.timezone(datetime.timedelta(hours=7))
NOW = datetime.datetime.now(VN)

GN = "https://news.google.com/rss/search?hl=vi&gl=VN&ceid=VN:vi&q="
FEEDS = [
    ("VnExpress", "https://vnexpress.net/rss/bat-dong-san.rss"),
    ("CafeF", "https://cafef.vn/bat-dong-san.rss"),
    ("Dân trí", "https://dantri.com.vn/rss/bat-dong-san.rss"),
    ("Tuổi Trẻ", "https://tuoitre.vn/rss/nha-dat.rss"),
    ("Thanh Niên", "https://thanhnien.vn/rss/kinh-te/dia-oc.rss"),
    ("VietnamNet", "https://vietnamnet.vn/rss/bat-dong-san.rss"),
    ("Google News", GN + urllib.parse.quote('"chung cư" Hà Nội when:1d')),
    ("Google News", GN + urllib.parse.quote('căn hộ giá bán Hà Nội when:1d')),
    ("Google News", GN + urllib.parse.quote('lãi suất vay mua nhà when:2d')),
]

# Nhóm tin + từ khóa (ưu tiên theo thứ tự)
GROUPS = [
    ("Giá & thị trường căn hộ", ["giá chung cư", "giá căn hộ", "giá nhà", "thị trường", "nguồn cung", "tăng giá", "giảm giá", "thanh khoản", "mở bán"]),
    ("Pháp lý & chính sách", ["luật", "nghị định", "thông tư", "sổ hồng", "sổ đỏ", "thuế", "quy định", "cấp sổ", "pháp lý", "bảng giá đất"]),
    ("Tài chính & lãi suất", ["lãi suất", "ngân hàng", "vay mua nhà", "tín dụng", "cho vay"]),
    ("Dự án & hạ tầng", ["dự án", "hạ tầng", "metro", "đường vành đai", "quy hoạch", "khởi công", "cầu"]),
    ("Nhà ở xã hội", ["nhà ở xã hội", "noxh"]),
    ("Sống & cải tạo căn hộ", ["nội thất", "cải tạo", "phòng cháy", "ban quản trị", "phí dịch vụ", "chung cư cũ"]),
]
# Thẻ từ khóa hiện dưới mỗi tin
THE = ["chung cư", "căn hộ", "hà nội", "giá nhà", "lãi suất", "vay mua nhà", "nhà ở xã hội", "sổ hồng", "thuế", "luật",
       "quy hoạch", "metro", "vành đai", "hạ tầng", "dự án", "mở bán", "nguồn cung", "cho thuê", "chung cư cũ", "đấu giá"]
MUST = ["chung cư", "căn hộ", "nhà ở", "bất động sản", "nhà đất", "lãi suất", "sổ hồng", "hà nội", "dự án"]
BOOST = ["chung cư", "căn hộ", "hà nội"]
# Tin nhắc tới tỉnh/thành khác mà không nhắc Hà Nội thì bỏ, vì khách của Hoàng Lan ở Hà Nội
TINH_KHAC = ["tp.hcm", "tphcm", "saigon", "tp hcm", "hồ chí minh", "sài gòn", "thủ đức", "đà nẵng", "hải phòng", "gia lai", "quy nhơn",
             "bình dương", "đồng nai", "khánh hòa", "nha trang", "bắc ninh", "hưng yên", "quảng ninh", "hạ long", "cần thơ",
             "long an", "bà rịa", "vũng tàu", "thanh hóa", "nghệ an", "huế", "quảng nam", "quảng ngãi", "lâm đồng", "đà lạt",
             "phan thiết", "bình thuận", "phú quốc", "kiên giang", "thái nguyên", "vĩnh phúc", "hải dương", "nam định",
             "ninh bình", "bình định", "tây ninh", "đắk lắk", "phú yên", "an giang", "hà tĩnh", "quảng trị", "bắc giang",
             "thái bình", "hà nam", "phú thọ"]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (BanTinBot; hoangthulan.vn)"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def clean(s):
    s = re.sub(r"<[^>]+>", " ", html.unescape(s or ""))
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def parse(src, data):
    items = []
    root = ET.fromstring(data)
    for it in root.iter("item"):
        title = clean(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        desc = clean(it.findtext("description"))
        pub = it.findtext("pubDate")
        try:
            dt = email.utils.parsedate_to_datetime(pub).astimezone(VN)
        except Exception:
            dt = NOW
        nguon = src
        if src == "Google News":
            s = it.find("source")
            if s is not None and s.text:
                nguon = s.text
                title = re.sub(r"\s+-\s+" + re.escape(s.text) + r"$", "", title)
            desc = ""
        items.append({"tieu_de": title, "link": link, "tom_tat": desc[:220], "nguon": nguon, "dt": dt})
    return items


def the_cua(t):
    s = (t["tieu_de"] + " " + t["tom_tat"]).lower()
    return [k for k in THE if k in s][:4]


def so(x):
    try:
        return float(str(x).replace(",", ""))
    except Exception:
        return None


def thi_truong():
    """Giá vàng, tỷ giá. Nguồn nào lỗi thì bỏ qua, không làm hỏng bản tin."""
    rows, nguon = [], []
    try:  # SJC: giá theo đồng/lượng
        req = urllib.request.Request("https://sjc.com.vn/GoldPrice/Services/PriceService.ashx",
                                     data=b"method=GetCurrentGoldPricesByBranch&BranchId=1",
                                     headers={"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.load(r).get("data", [])
        def sjc(match, ten):
            for d in data:
                n = (d.get("TypeName") or "").lower()
                if all(m in n for m in match):
                    mua, ban = so(d.get("BuyValue")), so(d.get("SellValue"))
                    if mua and ban:
                        k = 1e6 if mua > 1e6 else 1e3 if mua > 1e3 else 1
                        rows.append([ten, round(mua / k, 2), round(ban / k, 2), "triệu/lượng"])
                    return
        sjc(["sjc", "1l"], "Vàng miếng SJC")
        sjc(["nhẫn", "99"], "Vàng nhẫn SJC 99,99")
        if rows:
            nguon.append("SJC")
    except Exception as ex:
        print("Lỗi giá SJC", ex)
    try:  # Vietcombank: tỷ giá USD
        x = ET.fromstring(fetch("https://portal.vietcombank.com.vn/Usercontrols/TVPortal.TyGia/pXML.aspx"))
        for ex_ in x.iter("Exrate"):
            if ex_.get("CurrencyCode") == "USD":
                rows.append(["USD Vietcombank", so(ex_.get("Buy")), so(ex_.get("Sell")), "đồng"])
                nguon.append("Vietcombank")
    except Exception as ex:
        print("Lỗi tỷ giá Vietcombank", ex)
    try:  # Vàng thế giới
        p = so(json.loads(fetch("https://api.gold-api.com/price/XAU")).get("price"))
        if p:
            rows.append(["Vàng thế giới", None, round(p, 1), "USD/oz"])
            nguon.append("gold-api.com")
    except Exception as ex:
        print("Lỗi giá vàng thế giới", ex)
    return {"bang": rows, "nguon": nguon, "luc": NOW.strftime("%H:%M %d/%m")} if rows else None


def score(t):
    s = (t["tieu_de"] + " " + t["tom_tat"]).lower()
    if not any(k in s for k in MUST):
        return -1
    if "hà nội" not in s and any(k in s for k in TINH_KHAC):
        return -1
    sc = sum(3 for k in BOOST if k in s)
    sc += max(0, 24 - (NOW - t["dt"]).total_seconds() / 3600) / 6
    return sc


def group_of(t):
    s = (t["tieu_de"] + " " + t["tom_tat"]).lower()
    for g, kws in GROUPS:
        if any(k in s for k in kws):
            return g
    return "Tin khác"


TEMPLATES = {
    "Giá & thị trường căn hộ": ("TikTok 60s", "Giá chung cư lại có biến — người mua nên làm gì lúc này?", "Giải thích tin bằng 3 ý: chuyện gì xảy ra, ảnh hưởng tới người mua ở thật, nên chờ hay nên mua."),
    "Pháp lý & chính sách": ("TikTok / Reels 60s", "Quy định mới này có thể khiến bạn mất tiền nếu không biết!", "Tóm tắt quy định bằng ví dụ con số cụ thể, kết bằng 1 lời khuyên hành động."),
    "Tài chính & lãi suất": ("YouTube 5–8 phút", "Lãi suất thay đổi — khoản vay 2 tỷ của bạn sẽ trả thêm bao nhiêu mỗi tháng?", "Mở công cụ tính lãi vay trên web, demo trực tiếp 2 kịch bản lãi suất."),
    "Dự án & hạ tầng": ("TikTok 60s", "Khu này sắp có hạ tầng mới — căn hộ quanh đây có đáng mua?", "Chỉ bản đồ, nêu ưu/nhược, nhấn mạnh 'tin hạ tầng ≠ giá tăng ngay'."),
    "Nhà ở xã hội": ("Reels 45s", "Bạn có đủ điều kiện mua nhà ở xã hội không? Check trong 30 giây", "Checklist điều kiện, kêu gọi comment để được tư vấn."),
    "Sống & cải tạo căn hộ": ("TikTok trước–sau", "Căn hộ cũ 'lột xác' chỉ với vài hạng mục này", "Dùng ảnh/video căn hộ thực tế, so sánh trước–sau."),
    "Tin khác": ("Fanpage", "Tin nóng thị trường nhà đất sáng nay", "Bài post tóm tắt 3 tin đáng chú ý, hỏi ý kiến người theo dõi."),
}


def ideas_rule(top):
    out, seen = [], set()
    for t in top:
        g = t["nhom"]
        if g in seen:
            continue
        seen.add(g)
        fmt_, hook, goc = TEMPLATES.get(g, TEMPLATES["Tin khác"])
        out.append({"dinh_dang": fmt_, "tieu_de": f"{g}: {t['tieu_de']}", "hook": hook, "goc": goc,
                    "cta": "Comment 'TƯ VẤN' hoặc nhắn Zalo để Hoàng Lan phân tích căn hộ của bạn.",
                    "link": t["link"], "nguon_tin": t["nguon"]})
        if len(out) >= 5:
            break
    return out


def ideas_claude(top):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    news = "\n".join(f"- [{t['nhom']}] {t['tieu_de']} ({t['nguon']}) {t['link']}" for t in top[:15])
    prompt = f"""Bạn là trợ lý content cho Hoàng Lan, người tư vấn căn hộ chung cư Hà Nội, làm video TikTok, YouTube và Fanpage.
Dựa trên tin tức sáng nay dưới đây, đề xuất 5 ý tưởng content giúp người mua/bán căn hộ hiểu tin và tin tưởng Hoàng Lan.
Trả về DUY NHẤT một mảng JSON, mỗi phần tử có: dinh_dang (vd "TikTok 60s"), tieu_de, hook (câu mở đầu 3 giây), goc (góc khai thác, 1–2 câu), cta, link (link tin gốc).
Không bịa số liệu không có trong tin.

Tin tức:
{news}"""
    body = json.dumps({"model": os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5"), "max_tokens": 2000,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = json.load(r)["content"][0]["text"]
        arr = json.loads(txt[txt.index("["): txt.rindex("]") + 1])
        for i in arr:
            i.setdefault("nguon_tin", "Tin gốc")
        return arr[:6]
    except Exception as ex:
        print("Không gọi được Claude, dùng gợi ý mẫu:", ex)
        return None


def main():
    allitems = []
    for src, url in FEEDS:
        try:
            allitems += parse(src, fetch(url))
            print("OK", src, url[:60])
        except Exception as ex:
            print("Lỗi", src, ex)
    cutoff = NOW - datetime.timedelta(hours=36)
    seen, pool = set(), []
    for t in allitems:
        key = re.sub(r"\W+", "", t["tieu_de"].lower())[:60]
        if not t["tieu_de"] or key in seen or t["dt"] < cutoff:
            continue
        seen.add(key)
        sc = score(t)
        if sc >= 0:
            t["sc"] = sc
            pool.append(t)
    pool.sort(key=lambda t: t["sc"], reverse=True)
    # bỏ tin trùng: cùng một sự kiện nhiều báo đăng (giống chữ hoặc trùng con số)
    def words(x):
        return set(re.findall(r"\w+", x.lower()))

    def nums(x):
        return {n for n in re.findall(r"\d[\d.,]*\d", x) if len(n) >= 4}
    top = []
    for t in pool:
        w, n = words(t["tieu_de"]), nums(t["tieu_de"])
        if any(len(w & words(k["tieu_de"])) / max(1, len(w | words(k["tieu_de"]))) >= 0.4 or (n & nums(k["tieu_de"]))
               for k in top):
            continue
        top.append(t)
        if len(top) >= 15:
            break
    for t in top:
        t["nhom"] = group_of(t)
        t["gio"] = t["dt"].strftime("%H:%M %d/%m")
        t["the"] = the_cua(t)
    # top đã xếp theo điểm liên quan: 7 tin đầu là "tin đáng đọc"
    ideas = ideas_claude(top) or ideas_rule(top)
    tin = [{k: t[k] for k in ("tieu_de", "link", "tom_tat", "nguon", "gio", "nhom", "the")} for t in top]
    if not tin:
        print("Không có tin mới, giữ bản tin cũ.")
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    day = NOW.date().isoformat()
    json.dump({"ngay": day, "tao_luc": NOW.isoformat(timespec="minutes"), "tong_tin": len(seen), "xep_theo_diem": True,
               "tin": tin, "thi_truong": thi_truong(), "y_tuong": ideas},
              open(os.path.join(OUT_DIR, f"{day}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # chỉ giữ 60 ngày gần nhất
    for f in sorted(os.listdir(OUT_DIR))[:-60]:
        os.remove(os.path.join(OUT_DIR, f))
    print(f"Đã tạo bản tin {day}: {len(tin)} tin, {len(ideas)} ý tưởng")


if __name__ == "__main__":
    main()
