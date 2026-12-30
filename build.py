#!/usr/bin/env python3
"""
Build website tĩnh hoangthulan.vn
- Dữ liệu (cơ sở dữ liệu) nằm trong src/data và src/content
- Chạy:  python build.py      → tạo thư mục public/ sẵn sàng đưa lên hosting
"""
import json, os, re, shutil, html, datetime, glob
import markdown
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "public")
BASE = os.environ.get("BASE_PATH", "").rstrip("/")  # để trống khi dùng tên miền riêng

SITE = json.load(open(os.path.join(SRC, "data/site.json"), encoding="utf-8"))
CATS = json.load(open(os.path.join(SRC, "data/categories.json"), encoding="utf-8"))
CAT = {c["slug"]: c for c in CATS}
TODAY = datetime.date.today()
e = html.escape


def u(path):
    return BASE + path


def fix_links(s):
    if not BASE:
        return s
    return re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{BASE}/', s)


REVIEW = "review-du-an"  # chuyên mục Review dự án có trang riêng /review-du-an/
# Thông tin dự án ghi ở phần đầu bài review (dòng nào bỏ trống thì không hiện)
REVIEW_FIELDS = [("du_an", "Dự án"), ("vi_tri", "Vị trí"), ("chu_dau_tu", "Chủ đầu tư"), ("quy_mo", "Quy mô"),
                 ("ban_giao", "Năm hoàn thành"), ("loai_can", "Loại căn"), ("phap_ly", "Pháp lý"), ("gia_tham_khao", "Giá tham khảo")]


def cat_url(slug):
    return f"/{REVIEW}/" if slug == REVIEW else f"/chuyen-muc/{slug}/"


def vn_date(d):
    return d.strftime("%d/%m/%Y")


# ---------------------------------------------------------------- bài viết
def load_posts():
    posts = []
    for f in glob.glob(os.path.join(SRC, "content/bai-viet/*.md")):
        raw = open(f, encoding="utf-8").read()
        head, body = raw.split("\n---\n", 1)
        meta = {}
        for line in head.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
        meta["slug"] = os.path.basename(f)[:-3]
        meta["date"] = datetime.date.fromisoformat(meta["ngay"])
        if meta["date"] > TODAY:  # bài hẹn giờ: chưa tới ngày thì chưa đăng
            continue
        md = markdown.Markdown(extensions=["tables", "toc", "sane_lists"])
        meta["html"] = md.convert(body)
        meta["toc"] = md.toc_tokens
        words = len(re.sub(r"<[^>]+>", " ", meta["html"]).split())
        meta["phut_doc"] = max(2, round(words / 220))
        meta["noi_bat"] = meta.get("noi_bat") == "true"
        meta["doc_nhieu"] = int(meta.get("doc_nhieu", 0) or 0)
        meta["url"] = f"/{REVIEW}/{meta['slug']}/" if meta["chuyen_muc"] == REVIEW else f"/bai-viet/{meta['slug']}/"
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


POSTS = load_posts()


# ---------------------------------------------------------------- khung trang
def icon(name):
    paths = {
        "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
        "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
        "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
        "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
        "calc": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 7h8M8 11h2M12 11h2M16 11h0M8 15h2M12 15h2M8 18h2M12 18h4"/>',
        "doc": '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',
        "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
        "news": '<path d="M4 5h13v14H6a2 2 0 0 1-2-2z"/><path d="M17 9h3v8a2 2 0 0 1-2 2M8 9h5M8 13h5"/>',
        "home": '<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/>',
        "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9M17 6l3 3"/>',
        "check": '<path d="m5 12 5 5 9-10"/>',
    }
    return f'<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[name]}</svg>'


def brand_mark(light=False):
    d, lf = ("#FFFFFF", "#9BE07A") if light else ("#0B5D3B", "#6CC04A")
    return (f'<svg class="logo-svg" viewBox="0 0 120 120" aria-hidden="true"><path d="M14 62 L60 23 L106 62" fill="none" stroke="{d}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M37 63 V101 M37 81 H73 M73 63 V101 H95" fill="none" stroke="{d}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M82 43 C80 21 96 9 117 7 C119 29 105 43 82 43 Z" fill="{lf}"/></svg>')


def header(active=""):
    cats = "".join(f'<a href="{cat_url(c["slug"])}">{e(c["ten"])}</a>' for c in CATS if c["slug"] != REVIEW)
    def a(href, label, key):
        cls = ' class="active"' if key == active else ""
        return f'<a href="{href}"{cls}>{label}</a>'
    return f"""
<div class="topbar"><div class="wrap"><span>Chuyên căn hộ Nam Từ Liêm – Cầu Giấy · Chứng chỉ hành nghề NA-3512</span><a href="tel:{SITE['zalo']}">Hotline/Zalo: <b>{e(SITE['dien_thoai'])}</b></a></div></div>
<header class="site-header" id="top">
  <div class="wrap nav">
    <a class="logo" href="/" aria-label="{e(SITE['thuong_hieu'])} – Trang chủ">
      {brand_mark()}
      <span class="logo-text"><span class="logo-name">HOÀNG LAN <i>BĐS</i></span><small>Chung cư Nam Từ Liêm – Cầu Giấy</small></span>
    </a>
    <button class="menu-btn" aria-label="Mở menu" aria-expanded="false">{icon('menu')}</button>
    <nav class="menu">
      {a('/gioi-thieu/', 'Giới thiệu', 'about')}
      <div class="dd"><button class="dd-btn{' active' if active=='cat' else ''}">Kiến thức</button><div class="dd-menu">{cats}<a href="/bai-viet/">Tất cả bài viết</a></div></div>
      <div class="dd"><button class="dd-btn{' active' if active=='tool' else ''}">Tiện ích</button><div class="dd-menu">
        <a href="/tien-ich/tinh-lai-vay/">Tính lãi vay mua nhà</a>
        <a href="/tien-ich/thue-phi-sang-ten/">Ước tính thuế phí sang tên</a>
        <a href="/tien-ich/huong-nha-theo-tuoi/">Xem hướng nhà theo tuổi</a>
        <a href="/ban-tin/">Bản tin chung cư sáng nay</a>
        <a href="/cam-nang-mua-chung-cu/">Cẩm nang mua lần đầu (PDF)</a>
        <a href="/tien-ich/">Tất cả tiện ích</a></div></div>
      {a('/gia-chung-cu/', 'Giá chung cư', 'gia')}
      <div class="dd"><button class="dd-btn{' active' if active=='can' else ''}">Căn bán & thuê</button><div class="dd-menu">
        <a href="/can-ho-dang-ban-cho-thue/">Căn đang bán, cho thuê</a>
        <a href="/ky-gui-can-ho/">Ký gửi căn hộ</a></div></div>
      {a('/review-du-an/', 'Review dự án', 'review')}
      {a('/lien-he/', 'Liên hệ', 'contact')}
      <a class="btn btn-sm" href="/#tu-van">Tư vấn miễn phí</a>
    </nav>
  </div>
</header>"""


def socials_links(sep=" · "):
    names = [("facebook", "Facebook"), ("youtube", "YouTube"), ("tiktok", "TikTok")]
    return sep.join(f'<a href="{SITE[k]}" target="_blank" rel="noopener">{n}</a>' for k, n in names if SITE.get(k))


def socials_li():
    s = socials_links()
    return f'<li class="socials">{s}</li>' if s else ""


def footer():
    cats = "".join(f'<li><a href="{cat_url(c["slug"])}">{e(c["ten"])}</a></li>' for c in CATS)
    return f"""
<footer class="site-footer">
  <div class="wrap foot-grid">
    <div>
      <a class="logo logo-light" href="/">{brand_mark(True)}<span class="logo-text"><span class="logo-name">HOÀNG LAN <i>BĐS</i></span><small>Chung cư Nam Từ Liêm – Cầu Giấy</small></span></a>
      <p>{e(SITE['mo_ta'])}</p>
      <p class="disclaimer">Nội dung trên website chỉ mang tính tham khảo, không thay thế tư vấn pháp lý hoặc tài chính chuyên nghiệp và không cam kết lợi nhuận đầu tư.</p>
    </div>
    <div><h4>Chuyên mục</h4><ul>{cats}</ul></div>
    <div><h4>Tiện ích</h4><ul>
      <li><a href="/tien-ich/tinh-lai-vay/">Tính lãi vay</a></li>
      <li><a href="/tien-ich/thue-phi-sang-ten/">Thuế phí sang tên</a></li>
      <li><a href="/tien-ich/huong-nha-theo-tuoi/">Hướng nhà theo tuổi</a></li>
      <li><a href="/ban-tin/">Bản tin sáng nay</a></li>
      <li><a href="/gia-chung-cu/">Giá chung cư tháng này</a></li>
      <li><a href="/cam-nang-mua-chung-cu/">Cẩm nang mua lần đầu (PDF)</a></li></ul></div>
    <div><h4>Liên hệ</h4><ul>
      <li>Hotline/Zalo: <a href="tel:{SITE['zalo']}">{e(SITE['dien_thoai'])}</a></li>
      <li>Email: <a href="mailto:{SITE['email']}">{e(SITE['email'])}</a></li>
      <li><a href="/ky-gui-can-ho/">Ký gửi bán, cho thuê căn hộ</a></li>
      {socials_li()}</ul></div>
  </div>
  <div class="wrap copy">© {TODAY.year} {e(SITE['ten'])} · {e(SITE['ten_mien'])}</div>
</footer>
<a class="float-zalo" href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener" aria-label="Chat Zalo">Zalo</a>
<a class="float-call" href="tel:{SITE['zalo']}" aria-label="Gọi điện">{icon('phone')}</a>
<div class="mbar"><a href="tel:{SITE['zalo']}">{icon('phone')} Gọi {e(SITE['dien_thoai'])}</a><a href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener">Nhắn Zalo</a></div>"""


def page(path, title, body, desc=None, active="", image="og-image.jpg", noindex=False, extra_head=""):
    desc = desc or SITE["mo_ta"]
    full_title = title if title.endswith(SITE["ten"]) else f"{title} | {SITE['ten']}"
    canonical = SITE["url"] + path
    doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
{'<meta name="robots" content="noindex,follow">' if noindex else ''}
<meta property="og:type" content="website">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE['url']}/assets/img/{image}">
<meta property="og:url" content="{canonical}">
{f'<meta name="google-site-verification" content="{e(SITE["google_site_verification"])}">' if SITE.get("google_site_verification") else ''}
<meta name="theme-color" content="#0B5D3B">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700&family=Lora:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css">
{extra_head}
</head>
<body>
{header(active)}
<main>{body}</main>
{footer()}
<script>window.SITE={json.dumps({k: SITE[k] for k in ['form_endpoint','zalo','dien_thoai']}, ensure_ascii=False)};</script>
<script src="/assets/js/main.js" defer></script>
</body>
</html>"""
    write(path, fix_links(doc))


def write(path, content):
    fp = os.path.join(OUT, path.lstrip("/"))
    if path.endswith("/"):
        fp = os.path.join(fp, "index.html")
    os.makedirs(os.path.dirname(fp), exist_ok=True)
    open(fp, "w", encoding="utf-8").write(content)


# ---------------------------------------------------------------- thành phần
def meta_line(p):
    return f'<span class="meta">{vn_date(p["date"])} · {icon("clock")} {p["phut_doc"]} phút đọc</span>'


def card(p, big=False):
    c = CAT[p["chuyen_muc"]]
    return f"""<article class="card{' card-big' if big else ''}" data-cat="{p['chuyen_muc']}">
  <a class="card-img" href="{p['url']}"><img src="/assets/img/{p['anh']}" alt="{e(p['tieu_de'])}" loading="lazy"></a>
  <div class="card-body">
    <a class="tag" href="{cat_url(c['slug'])}">{e(c['ten'])}</a>
    <h3><a href="{p['url']}">{e(p['tieu_de'])}</a></h3>
    <p>{e(p['tom_tat'])}</p>
    {meta_line(p)}
  </div>
</article>"""


def review_item(p):
    du_an = f'<span class="rv-proj">{icon("home")} {e(p["du_an"])}{(" · " + e(p["vi_tri"])) if p.get("vi_tri") else ""}</span>' if p.get("du_an") else ""
    return f"""<article class="rv-item">
  <a class="rv-img" href="{p['url']}"><img src="/assets/img/{p['anh']}" alt="{e(p['tieu_de'])}" loading="lazy"></a>
  <div class="rv-body">
    {du_an}
    <h3><a href="{p['url']}">{e(p['tieu_de'])}</a></h3>
    <p>{e(p['tom_tat'])}</p>
    {meta_line(p)}
  </div>
</article>"""


def review_info(p):
    rows = "".join(f"<tr><th>{lab}</th><td>{e(p[k])}</td></tr>" for k, lab in REVIEW_FIELDS if p.get(k))
    if not rows:
        return ""
    src = f'<p class="rv-src">Nguồn thông tin: {e(p["nguon"])}</p>' if p.get("nguon") else ""
    return f'<div class="rv-info"><b>Thông tin dự án</b><table>{rows}</table>{src}</div>'


def lead_form(title="Để lại thông tin, Hoàng Lan sẽ gọi lại"):
    kv = "".join(f"<option>{e(k)}</option>" for k in SITE["khu_vuc"])
    ns = "".join(f"<option>{e(k)}</option>" for k in SITE["ngan_sach"])
    return f"""
<section class="section lead" id="tu-van">
  <div class="wrap lead-grid">
    <div>
      <span class="eyebrow">Tư vấn 1-1 miễn phí</span>
      <h2>{title}</h2>
      <ul class="checks">
        <li>{icon('check')} Gọi lại trong ngày làm việc</li>
        <li>{icon('check')} Bảo mật tuyệt đối thông tin của bạn</li>
        <li>{icon('check')} Nhận xét thẳng thắn: căn đó đắt hay rẻ, nên hay không</li>
        <li>{icon('check')} Gửi bạn ảnh, video thực tế các căn phù hợp</li>
      </ul>
    </div>
    <form class="form" id="lead-form" novalidate>
      <div class="seg" role="radiogroup" aria-label="Nhu cầu">
        <label><input type="radio" name="nhu_cau" value="Mua căn hộ" checked><span>Tôi muốn mua</span></label>
        <label><input type="radio" name="nhu_cau" value="Bán căn hộ"><span>Tôi muốn bán</span></label>
        <label><input type="radio" name="nhu_cau" value="Cho thuê / Thuê"><span>Thuê / cho thuê</span></label>
      </div>
      <label>Họ và tên *<input name="ho_ten" required autocomplete="name"></label>
      <label>Số điện thoại / Zalo *<input name="dien_thoai" required inputmode="tel" autocomplete="tel"></label>
      <div class="row2">
        <label>Khu vực quan tâm<select name="khu_vuc">{kv}</select></label>
        <label>Ngân sách<select name="ngan_sach">{ns}</select></label>
      </div>
      <label>Ghi chú<textarea name="ghi_chu" rows="3" placeholder="Ví dụ: cần căn 2 phòng ngủ gần trường cho con…"></textarea></label>
      <button class="btn btn-block" type="submit">Gửi thông tin</button>
      <p class="form-msg" role="status"></p>
    </form>
  </div>
</section>"""


def author_box():
    return f"""
<section class="section author">
  <div class="wrap author-grid">
    <img src="/assets/img/tac-gia.jpg" alt="{e(SITE['ten'])}" loading="lazy">
    <div>
      <span class="eyebrow">Người viết</span>
      <h2>{e(SITE['ten'])}</h2>
      <p>Mình là Hoàng Lan — người làm nghề tư vấn căn hộ chung cư tại Hà Nội và cũng là một người mẹ hiểu rõ việc chọn một tổ ấm quan trọng thế nào. Blog này là nơi mình chia sẻ lại những kinh nghiệm thực tế khi mua, bán, cải tạo căn hộ, viết bằng ngôn ngữ dễ hiểu nhất để bạn tự tin ra quyết định.</p>
      <a class="link-arrow" href="/gioi-thieu/">Đọc thêm về mình {icon('arrow')}</a>
    </div>
  </div>
</section>"""


GALLERY = [("can-ho-01.jpg", "Phòng khách"), ("can-ho-04.jpg", "Không gian bếp – ăn"), ("can-ho-06.jpg", "Phòng ngủ master"),
           ("can-ho-05.jpg", "Bàn ăn và tủ bếp"), ("mipec-4pn-view-cua-so-lan.jpg", "Chị Lan giới thiệu view cửa sổ – MIPEC 4PN"), ("can-ho-10.jpg", "Phòng ngủ nhỏ"),
           ("can-ho-07.jpg", "Phòng ngủ 2"), ("can-ho-09.jpg", "Phòng tắm"), ("mipec-4pn-phong-khach-doc.jpg", "Phòng khách – MIPEC 4PN")]


def gallery():
    items = "".join(f'<figure><a href="/assets/img/{f}" class="lb"><img src="/assets/img/{f}" alt="{e(t)}" loading="lazy"></a><figcaption>{e(t)}</figcaption></figure>' for f, t in GALLERY)
    return f"""
<section class="section alt">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Căn hộ thực tế</span><h2>Hình ảnh một số căn hộ thực tế</h2></div>
    <a class="link-arrow" href="/bai-viet/cai-tao-can-ho-cu-hang-muc-uu-tien/">Kinh nghiệm cải tạo {icon('arrow')}</a></div>
    <div class="gallery">{items}</div>
  </div>
</section>"""


# ---------------------------------------------------------------- căn đang bán, cho thuê
CAN = json.load(open(os.path.join(SRC, "data/can-ho.json"), encoding="utf-8"))
DU_AN = {d["slug"]: d for d in CAN["du_an"]}
TEN_DA = ", ".join(d["ten"] for d in CAN["du_an"])
CAN_URL = "/can-ho-dang-ban-cho-thue/"
CAN_NGAY = f"Căn bán cập nhật {CAN['cap_nhat']}, căn thuê cập nhật {CAN.get('cap_nhat_thue', CAN['cap_nhat'])}"


def can_card(c):
    d = DU_AN[c["du_an"]]
    loai = "Đang bán" if c["loai"] == "ban" else "Cho thuê"
    tieu_de = f'{c["pn"]}PN · {c["dien_tich"]} m² · {d["ten"]}'
    hoi = f'Chào chị Lan, em muốn hỏi căn {loai.lower()} {c["pn"]}PN {c["dien_tich"]} m² tại {d["ten"]}, giá {c["gia"]}.'
    return f"""<article class="card can" data-cat="{c['du_an']}">
  <div class="card-img can-img"><img src="/assets/img/can/{c['anh']}" alt="Căn {e(tieu_de)}" loading="lazy">
    <span class="can-badge can-{c['loai']}">{loai}</span><span class="can-minh-hoa">{"Ảnh minh họa căn cùng loại" if c.get("anh_minh_hoa") else "Ảnh căn cùng loại tại dự án"}</span></div>
  <div class="card-body">
    <span class="tag">{e(d['ten'])}</span>
    <h3>{c['pn']} phòng ngủ · {c['dien_tich']} m²</h3>
    <div class="can-gia">{e(c['gia'])}</div>
    <p>{e(c['ghi_chu'])}. {c['wc']} vệ sinh.</p>
    <div class="can-lh"><a class="btn btn-sm can-hoi" href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener" data-msg="{e(hoi)}">Zalo {SITE['dien_thoai']}</a>
    <a class="btn btn-sm btn-ghost" href="tel:{SITE['zalo']}">Gọi ngay</a></div>
  </div>
</article>"""


def can_block(loai, ds):
    chips = '<button class="chip active" data-filter="all">Tất cả dự án</button>' + "".join(
        f'<button class="chip" data-filter="{d["slug"]}">{e(d["ten"])}</button>' for d in CAN["du_an"])
    return f"""<div class="can-block"><h3 class="can-h">{'Căn đang bán' if loai == 'ban' else 'Căn cho thuê'}</h3>
    <div class="chips">{chips}</div>
    <div class="grid3 filterable">{''.join(can_card(c) for c in ds)}</div></div>"""


def can_home():
    # Trang chủ: mỗi dự án 1 căn bán + 1 căn thuê giá tốt nhất
    chon = [next(c for c in CAN["can"] if c["du_an"] == d and c["loai"] == l) for l in ("ban", "thue") for d in DU_AN]
    return f"""
<section class="section alt" id="can-ho">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">{CAN_NGAY}</span><h2>Căn đang bán, cho thuê giá tốt</h2>
    <p class="muted">{e(TEN_DA)}. Giá chủ nhà gửi, có thể thương lượng.</p></div>
    <a class="link-arrow" href="{CAN_URL}">Xem cả {len(CAN['can'])} căn {icon('arrow')}</a></div>
    <div class="{ {4: 'grid4', 5: 'grid5'}.get(len(DU_AN), 'grid3') }">{''.join(can_card(c) for c in chon)}</div>
  </div>
</section>"""


def build_can():
    ban = [c for c in CAN["can"] if c["loai"] == "ban"]
    thue = [c for c in CAN["can"] if c["loai"] == "thue"]
    body = f"""
<section class="page-head"><div class="wrap">
  <span class="eyebrow">{CAN_NGAY}</span>
  <h1>Căn hộ đang bán, cho thuê giá tốt</h1>
  <p class="lead-text">Mỗi dự án {e(TEN_DA)}, Hoàng Lan chọn ra 3 căn bán và 3 căn cho thuê có giá tốt nhất, từ 2 đến 4 phòng ngủ. Giá chủ nhà gửi, có thể thương lượng. Nhắn Zalo để nhận ảnh thật, video và hẹn xem nhà.</p>
</div></section>
<section class="section"><div class="wrap">
  {can_block('ban', ban)}
  {can_block('thue', thue)}
  <p class="can-note">Ảnh trên web là ảnh căn cùng loại phòng ngủ tại dự án để bạn hình dung. Giá và tình trạng căn thay đổi nhanh, Hoàng Lan sẽ xác nhận lại khi bạn hỏi.</p>
</div></section>
{lead_form()}"""
    page(CAN_URL, "Căn hộ đang bán, cho thuê giá tốt: " + TEN_DA, body, active="can",
         desc="Căn 2, 3, 4 phòng ngủ đang bán và cho thuê giá tốt tại " + TEN_DA + ". " + CAN_NGAY + ".")



# ---------------------------------------------------------------- giá chung cư theo tháng
GIA = json.load(open(os.path.join(SRC, "data/gia-chung-cu.json"), encoding="utf-8"))
GIA_URL = "/gia-chung-cu/"
NGAN_SACH = [("Dưới 5 tỷ", 0, 5), ("5 – 7 tỷ", 5, 7), ("7 – 9 tỷ", 7, 9), ("9 – 11 tỷ", 9, 11), ("11 – 13 tỷ", 11, 13), ("Từ 13 tỷ", 13, 999)]


def med(xs):
    xs = sorted(xs)
    n = len(xs)
    if not n:
        return None
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def so(x, d=1):
    s = f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}"
    return s.replace(".", ",")


def ty(x):
    return f"{so(x, 2)} tỷ"


def trm2(x):
    return f"{so(x, 1)} tr/m²"


def tr(x):
    return f"{so(x, 1)} tr"


def don_gia(r):
    return r[2] * 1000 / r[0]


def khoang(xs, f):
    return f(min(xs)) if min(xs) == max(xs) else f"{f(min(xs))} – {f(max(xs))}"


def gia_url(d):
    return f"{GIA_URL}{d['slug']}/"


def gia_tom_tat(d):
    b, t = d["ban"], d["thue"]
    return {"n_ban": len(b), "n_thue": len(t), "med_gia": med([r[2] for r in b]), "med_dg": med([don_gia(r) for r in b]),
            "khoang": khoang([r[2] for r in b], ty), "med_thue": med([r[2] for r in t])}


def bang_theo_pn(d):
    rows = ""
    for pn in (2, 3, 4):
        b = [r for r in d["ban"] if r[1] == pn]
        t = [r for r in d["thue"] if r[1] == pn]
        if not b and not t:
            continue
        mb, mt = (med([r[2] for r in b]) if b else None), (med([r[2] for r in t]) if t else None)
        ys = f"{so(mt * 12 / (mb * 1000) * 100, 1)}%" if mb and mt else "–"
        rows += (f"<tr><td><b>{pn} PN</b></td><td>{khoang([r[0] for r in b], lambda x: so(x, 1)) + ' m²' if b else '–'}</td>"
                 f"<td>{len(b)}</td><td>{khoang([r[2] for r in b], ty) if b else '–'}</td><td>{ty(mb) if mb else '–'}</td>"
                 f"<td>{trm2(med([don_gia(r) for r in b])) if b else '–'}</td><td>{khoang([r[2] for r in t], tr) if t else '–'}</td><td>{ys}</td></tr>")
    return f"""<div class="tbl-scroll"><table class="gia-tbl"><thead><tr><th>Loại căn</th><th>Diện tích</th><th>Số căn bán</th><th>Khoảng giá chào</th>
<th>Giá trung vị</th><th>Đơn giá trung vị</th><th>Giá thuê/tháng</th><th>Lợi suất thuê*</th></tr></thead><tbody>{rows}</tbody></table></div>"""


def bang_ngan_sach(ds):
    head = "".join(f"<th>{e(d['ten'])}</th>" for d in ds)
    rows = ""
    for lab, lo, hi in NGAN_SACH:
        cells = ""
        for d in ds:
            m = [r for r in d["ban"] if lo <= r[2] < hi]
            if m:
                pns = sorted({r[1] for r in m})
                cells += f"<td><b>{len(m)} căn</b><br><small>{f'{pns[0]}–{pns[-1]}' if len(pns) > 1 else pns[0]} PN, {khoang([r[0] for r in m], lambda x: so(x, 0))} m²</small></td>"
            else:
                cells += "<td>–</td>"
        rows += f"<tr><td><b>{lab}</b></td>{cells}</tr>"
    return f'<div class="tbl-scroll"><table class="gia-tbl"><thead><tr><th>Ngân sách</th>{head}</tr></thead><tbody>{rows}</tbody></table></div>'


def gia_luu_y():
    return f"<p><b>Lưu ý:</b> {e(GIA['luu_y'])}</p>" if GIA.get("luu_y") else ""


def gia_cach_doc():
    return f"""<h2 id="cach-doc">Cách đọc bảng giá này</h2>
<ul>
<li><b>Đây là giá chào, không phải giá chốt.</b> Giá chủ nhà đưa ra thường cao hơn giá giao dịch thật, nhất là với căn mới rao. Khi đàm phán, nhiều căn còn bớt được một phần.</li>
<li><b>Giá trung vị</b> là mức đứng giữa khi xếp các căn từ thấp đến cao. Mình dùng trung vị thay cho trung bình để vài căn quá đắt hay quá rẻ không kéo lệch con số.</li>
<li><b>Đơn giá</b> = giá chào chia diện tích chủ nhà báo. Có căn ghi diện tích tim tường, có căn ghi thông thủy, nên chỉ dùng để so sánh tương đối.</li>
<li><b>Lợi suất thuê*</b> = giá thuê trung vị nhân 12 tháng, chia giá bán trung vị cùng loại căn. Con số này chưa trừ phí quản lý, thời gian trống nhà, thuế cho thuê và hao mòn nội thất.</li>
<li>{e(GIA['ghi_chu_cach_lay'])}</li>
</ul>
<p class="rv-src">Nguồn số liệu: {e(GIA['nguon'])} Cập nhật {GIA['cap_nhat']}, lần sau dự kiến {GIA['lan_sau']}.</p>"""


def gia_side_toc(items):
    return '<aside class="toc"><b>Nội dung</b><ol>' + "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in items) + "</ol></aside>"


def build_gia():
    ds = GIA["du_an"]
    tt = {d["slug"]: gia_tom_tat(d) for d in ds}
    n_ban = sum(v["n_ban"] for v in tt.values())
    ten_ds = ", ".join(d["ten"] for d in ds[:-1]) + " và " + ds[-1]["ten"]
    n_thue = sum(v["n_thue"] for v in tt.values())
    rows = "".join(f"""<tr><td><a href="{gia_url(d)}"><b>{e(d['ten'])}</b></a><br><small>{e(d['quan'])}</small></td><td>{tt[d['slug']]['n_ban']}</td>
<td>{tt[d['slug']]['khoang']}</td><td>{ty(tt[d['slug']]['med_gia'])}</td><td><b>{trm2(tt[d['slug']]['med_dg'])}</b></td><td>{tr(tt[d['slug']]['med_thue'])}</td></tr>""" for d in ds)
    pn_rows = ""
    for pn in (2, 3, 4):
        cells = ""
        for d in ds:
            b = [r[2] for r in d["ban"] if r[1] == pn]
            cells += f"<td>{ty(med(b))}</td>" if len(b) >= 2 else "<td>–</td>"
        pn_rows += f"<tr><td><b>{pn} PN</b></td>{cells}</tr>"
    head = "".join(f"<th>{e(d['ten'])}</th>" for d in ds)
    re_nhat = min(ds, key=lambda d: tt[d["slug"]]["med_dg"])
    dat_nhat = max(ds, key=lambda d: tt[d["slug"]]["med_dg"])
    m3 = {d["ten"]: med([r[2] for r in d["ban"] if r[1] == 3]) for d in ds}
    cards = "".join(f"""<a class="tool" href="{gia_url(d)}"><span class="tool-ic">{icon('doc')}</span><h3>Bảng giá {e(d['ten'])}</h3>
<p>{e(d['dia_chi'])}. Đơn giá trung vị {trm2(tt[d['slug']]['med_dg'])}.</p><span class="link-arrow">Xem bảng giá {icon('arrow')}</span></a>""" for d in ds)
    toc = [("tom-tat", "Tóm tắt nhanh"), ("theo-du-an", "Giá theo dự án"), ("theo-pn", "Giá theo số phòng ngủ"),
           ("ngan-sach", "Ngân sách nào mua được căn nào"), ("cach-doc", "Cách đọc bảng giá"), ("nen-mua", "Có nên mua lúc này?")]
    body = f"""
<section class="page-head"><div class="wrap"><nav class="crumbs"><a href="/">Trang chủ</a> / Giá chung cư</nav>
<span class="eyebrow">Cập nhật {GIA['cap_nhat']}</span>
<h1>Giá chung cư Cầu Giấy, Nam Từ Liêm tháng {GIA['thang']}</h1>
<p class="lead-text">Hoàng Lan tổng hợp {n_ban} căn đang bán và {n_thue} tin cho thuê tại {e(ten_ds)}, rồi tính giá trung vị theo dự án, theo số phòng ngủ và theo ngân sách. Bảng cập nhật mỗi tháng.</p></div></section>
<section class="section"><div class="wrap post-grid">
{gia_side_toc(toc)}
<div class="prose">
<div class="rv-info" id="tom-tat"><b>Tóm tắt nhanh tháng {GIA['thang']}</b><ul>
<li>Đơn giá trung vị thấp nhất: <b>{e(re_nhat['ten'])}</b> ({trm2(tt[re_nhat['slug']]['med_dg'])}).</li>
<li>Đơn giá trung vị cao nhất: <b>{e(dat_nhat['ten'])}</b> ({trm2(tt[dat_nhat['slug']]['med_dg'])}).</li>
<li>Giá trung vị căn 3 phòng ngủ: từ {ty(min(m3.values()))} ({e(min(m3, key=m3.get))}) đến {ty(max(m3.values()))} ({e(max(m3, key=m3.get))}).</li>
<li>Giá thuê trung vị cả {len(ds)} dự án: 2 ngủ khoảng {tr(med([r[2] for d in ds for r in d['thue'] if r[1] == 2]))}, 3 ngủ khoảng {tr(med([r[2] for d in ds for r in d['thue'] if r[1] == 3]))} mỗi tháng.</li></ul></div>
{gia_luu_y()}
<h2 id="theo-du-an">Giá chào bán theo dự án</h2>
<div class="tbl-scroll"><table class="gia-tbl"><thead><tr><th>Dự án</th><th>Số căn bán</th><th>Khoảng giá chào</th><th>Giá trung vị</th><th>Đơn giá trung vị</th><th>Giá thuê trung vị</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>Bấm tên dự án để xem bảng giá chi tiết theo từng loại căn, giá thuê và các căn Hoàng Lan đang có.</p>
<h2 id="theo-pn">Giá trung vị theo số phòng ngủ</h2>
<div class="tbl-scroll"><table class="gia-tbl"><thead><tr><th>Loại căn</th>{head}</tr></thead><tbody>{pn_rows}</tbody></table></div>
<p>Ô có dấu “–” là loại căn có quá ít căn để tính.</p>
<h2 id="ngan-sach">Ngân sách nào mua được căn nào</h2>
<p>Số căn đang bán nằm trong từng khoảng ngân sách, kèm loại căn và diện tích thường gặp:</p>
{bang_ngan_sach(ds)}
<p>Bạn có thể dùng <a href="/tien-ich/tinh-lai-vay/">công cụ tính lãi vay</a> để biết mỗi tháng phải trả bao nhiêu nếu vay một phần, và <a href="/tien-ich/thue-phi-sang-ten/">ước tính thuế phí sang tên</a> để cộng thêm chi phí giao dịch.</p>
{gia_cach_doc()}
<h2 id="nen-mua">Có nên mua lúc này?</h2>
<p>Bảng giá chỉ cho bạn biết mặt bằng chung. Quyết định mua hay chờ nên dựa trên nhu cầu ở thật, khả năng trả nợ của gia đình và việc căn cụ thể đó có đúng giá hay không. Nếu bạn mua để ở và đã tìm được căn hợp, đừng chỉ chờ giá giảm vì căn đẹp thường đi nhanh. Nếu mua để cho thuê, hãy nhìn cột lợi suất thuê ở từng dự án và trừ đi các chi phí trước khi xuống tiền.</p>
<p>Mình sẵn sàng xem giúp bạn một căn cụ thể: đặt nó cạnh các căn cùng loại đang rao để biết giá chào đang cao hay hợp lý.</p>
</div></div></section>
<section class="section alt"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Bảng giá từng dự án</span><h2>Chi tiết theo dự án</h2></div></div>
<div class="tools">{cards}</div></div></section>
{lead_form("Gửi ngân sách, Hoàng Lan lọc căn đúng tầm tiền cho bạn")}"""
    page(GIA_URL, f"Giá chung cư Cầu Giấy, Nam Từ Liêm tháng {GIA['thang']}: {ten_ds}", body, active="gia",
         desc=f"Bảng giá chào bán, cho thuê căn hộ {ten_ds} tháng {GIA['thang']}: giá trung vị theo dự án, số phòng ngủ và ngân sách.")
    for d in ds:
        build_gia_du_an(d, tt[d["slug"]])


def build_gia_du_an(d, t):
    can = [c for c in CAN["can"] if c["du_an"] == d["can_ho_slug"]]
    rv = f'<p>Muốn biết thêm về vị trí, tiện ích, ưu nhược điểm? Đọc <a href="{d["review"]}">bài review {e(d["ten"])}</a>.</p>' if d.get("review") else ""
    nb = f"<p>{e(d['ngoai_bang'])}</p>" if d.get("ngoai_bang") else ""
    khac = "".join(f'<li><a href="{gia_url(x)}">Bảng giá {e(x["ten"])} tháng {GIA["thang"]}</a></li>' for x in GIA["du_an"] if x is not d)
    can_html = f"""<section class="section alt"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Hoàng Lan đang có</span><h2>Căn đang bán, cho thuê tại {e(d['ten'])}</h2></div>
<a class="link-arrow" href="{CAN_URL}">Xem tất cả căn {icon('arrow')}</a></div><div class="grid3">{''.join(can_card(c) for c in can)}</div></div></section>""" if can else ""
    toc = [("tom-tat", "Tóm tắt"), ("theo-pn", "Giá theo loại căn"), ("nhan-xet", "Nhận xét của Hoàng Lan"), ("cach-doc", "Cách đọc bảng giá")]
    body = f"""
<section class="page-head"><div class="wrap"><nav class="crumbs"><a href="/">Trang chủ</a> / <a href="{GIA_URL}">Giá chung cư</a> / {e(d['ten'])}</nav>
<span class="eyebrow">Cập nhật {GIA['cap_nhat']}</span>
<h1>Bảng giá {e(d['ten'])} tháng {GIA['thang']}</h1>
<p class="lead-text">{e(d['dia_chi'])}. Tổng hợp {t['n_ban']} căn đang bán và {t['n_thue']} tin cho thuê, loại 2–4 phòng ngủ.</p></div></section>
<section class="section"><div class="wrap post-grid">
{gia_side_toc(toc)}
<div class="prose">
<div class="gia-stats" id="tom-tat">
  <div><small>Giá trung vị</small><b>{ty(t['med_gia'])}</b></div>
  <div><small>Đơn giá trung vị</small><b>{trm2(t['med_dg'])}</b></div>
  <div><small>Khoảng giá chào</small><b>{t['khoang']}</b></div>
  <div><small>Giá thuê trung vị</small><b>{tr(t['med_thue'])}/tháng</b></div>
</div>
<h2 id="theo-pn">Giá theo loại căn</h2>
{bang_theo_pn(d)}
{gia_luu_y()}
{nb}
<h2 id="nhan-xet">Nhận xét của Hoàng Lan</h2>
<p>{e(d['nhan_xet'])}</p>
{rv}
{gia_cach_doc()}
<h3>Bảng giá dự án khác</h3><ul>{khac}<li><a href="{GIA_URL}">So sánh giá {len(GIA["du_an"])} dự án</a></li></ul>
<div class="cta-box"><div><h3>Muốn biết một căn ở {e(d['ten'])} đắt hay rẻ?</h3><p>Gửi tầng, diện tích và giá chủ nhà chào, Hoàng Lan so với các căn cùng loại giúp bạn.</p></div>
<div class="cta-btns"><a class="btn" href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener">Nhắn Zalo</a><a class="btn btn-ghost" href="#tu-van">Lọc căn theo ngân sách</a></div></div>
</div></div></section>
{can_html}
{lead_form("Gửi ngân sách, Hoàng Lan lọc căn đúng tầm tiền cho bạn")}"""
    page(gia_url(d), f"Bảng giá {d['ten']} tháng {GIA['thang']}: giá bán, giá thuê căn 2–4PN", body, active="gia",
         desc=f"Giá chào bán, cho thuê căn hộ {d['ten']} ({d['dia_chi']}) tháng {GIA['thang']}: trung vị {ty(t['med_gia'])}, đơn giá {trm2(t['med_dg'])}, giá thuê theo số phòng ngủ.")


def gia_home():
    rows = ""
    for d in GIA["du_an"]:
        t = gia_tom_tat(d)
        rows += f'<tr><td><a href="{gia_url(d)}"><b>{e(d["ten"])}</b></a></td><td>{t["khoang"]}</td><td><b>{trm2(t["med_dg"])}</b></td><td>{tr(t["med_thue"])}</td></tr>'
    return f"""
<section class="section">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Giá chung cư tháng {GIA['thang']}</span><h2>Giá chào bán, cho thuê đang ở mức nào?</h2>
    <p class="muted">Giá bán từ bảng hàng căn đang bán, giá thuê từ tin công khai và căn chủ nhà gửi, cập nhật {GIA['cap_nhat']}.</p></div>
    <a class="link-arrow" href="{GIA_URL}">Xem bảng giá đầy đủ {icon('arrow')}</a></div>
    <div class="tbl-scroll"><table class="gia-tbl"><thead><tr><th>Dự án</th><th>Khoảng giá chào bán</th><th>Đơn giá trung vị</th><th>Giá thuê trung vị</th></tr></thead><tbody>{rows}</tbody></table></div>
  </div>
</section>"""


KHACH = json.load(open(os.path.join(SRC, "data/khach-hang.json"), encoding="utf-8"))["nhan_xet"]
VIDEO = json.load(open(os.path.join(SRC, "data/video.json"), encoding="utf-8"))["video"]


def khach_home():
    if not KHACH:
        return ""
    items = "".join(f"""<figure class="quote"><blockquote>“{e(k['loi'])}”</blockquote><figcaption><b>{e(k['ten'])}</b><span>{e(k.get('mo_ta', ''))}</span></figcaption></figure>""" for k in KHACH)
    return f"""<section class="section"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Khách hàng nói gì</span><h2>Những người đã làm việc cùng Hoàng Lan</h2></div></div>
<div class="grid3">{items}</div></div></section>"""


def video_home():
    if not VIDEO:
        return ""
    items = "".join(f"""<a class="video" href="https://www.youtube.com/watch?v={e(v['youtube'])}" target="_blank" rel="noopener"><span class="video-img"><img src="https://i.ytimg.com/vi/{e(v['youtube'])}/hqdefault.jpg" alt="{e(v['tieu_de'])}" loading="lazy"><i>▶</i></span><h3>{e(v['tieu_de'])}</h3></a>""" for v in VIDEO[:3])
    yt = f'<a class="link-arrow" href="{SITE["youtube"]}" target="_blank" rel="noopener">Xem kênh YouTube {icon("arrow")}</a>' if SITE.get("youtube") else ""
    return f"""<section class="section alt"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Video review</span><h2>Đi xem căn hộ cùng Hoàng Lan</h2></div>{yt}</div>
<div class="grid3">{items}</div></div></section>"""


def build_ky_gui():
    du_an = "".join(f"<option>{e(d['ten'])}</option>" for d in CAN["du_an"]) + "<option>Dự án khác</option>"
    body = f"""
<section class="page-head"><div class="wrap"><nav class="crumbs"><a href="/">Trang chủ</a> / Ký gửi căn hộ</nav>
<span class="eyebrow">Dành cho chủ nhà</span><h1>Ký gửi bán, cho thuê căn hộ cùng Hoàng Lan</h1>
<p class="lead-text">Bạn có căn hộ ở Nam Từ Liêm, Cầu Giấy muốn bán hoặc cho thuê? Gửi thông tin, Hoàng Lan định giá miễn phí và tìm khách thật cho bạn.</p></div></section>
<section class="section"><div class="wrap lead-grid">
  <div>
    <h2>Hoàng Lan làm gì cho căn của bạn</h2>
    <ul class="checks">
      <li>{icon('check')} <span><b>Định giá miễn phí</b> dựa trên <a href="{GIA_URL}">bảng giá các dự án tháng này</a> và căn cùng loại đang chào</span></li>
      <li>{icon('check')} <span><b>Chụp ảnh, quay video</b> căn hộ để đăng tin đẹp, đúng thực tế</span></li>
      <li>{icon('check')} <span><b>Đăng trên website</b> mục căn bán, cho thuê và các kênh của Hoàng Lan</span></li>
      <li>{icon('check')} <span><b>Lọc khách, dẫn xem nhà</b>, bạn không phải nghe điện thoại cả ngày</span></li>
      <li>{icon('check')} <span><b>Hỗ trợ giấy tờ</b> từ đặt cọc đến công chứng, sang tên hoặc ký hợp đồng thuê</span></li>
    </ul>
    <p class="muted">Phí môi giới được thỏa thuận rõ ràng trước khi nhận ký gửi.</p>
  </div>
  <form class="form zalo-form" novalidate data-title="Ký gửi căn hộ">
    <div class="seg" role="radiogroup" aria-label="Nhu cầu">
      <label><input type="radio" name="Nhu cầu" value="Bán căn hộ" checked><span>Tôi muốn bán</span></label>
      <label><input type="radio" name="Nhu cầu" value="Cho thuê căn hộ"><span>Tôi muốn cho thuê</span></label>
    </div>
    <div class="row2">
      <label>Dự án<select name="Dự án">{du_an}</select></label>
      <label>Số phòng ngủ<select name="Số phòng ngủ"><option>1PN</option><option>2PN</option><option selected>3PN</option><option>4PN</option><option>Duplex, penthouse</option></select></label>
    </div>
    <div class="row2">
      <label>Diện tích (m²)<input name="Diện tích" inputmode="decimal" placeholder="Ví dụ: 104"></label>
      <label>Giá mong muốn<input name="Giá mong muốn" placeholder="Ví dụ: 8,5 tỷ hoặc 18 triệu/tháng"></label>
    </div>
    <label>Họ và tên *<input name="Họ tên" required autocomplete="name"></label>
    <label>Số điện thoại / Zalo *<input name="Điện thoại" required inputmode="tel" autocomplete="tel"></label>
    <label>Ghi chú<textarea name="Ghi chú" rows="3" placeholder="Tầng, hướng, nội thất, tình trạng sổ…"></textarea></label>
    <button class="btn btn-block" type="submit">Gửi thông tin ký gửi</button>
    <p class="form-msg" role="status"></p>
  </form>
</div></section>"""
    page("/ky-gui-can-ho/", "Ký gửi bán, cho thuê căn hộ Nam Từ Liêm, Cầu Giấy", body, active="can",
         desc="Ký gửi căn hộ chung cư Nam Từ Liêm, Cầu Giấy với Hoàng Lan: định giá miễn phí, chụp ảnh, đăng tin, dẫn khách xem và hỗ trợ giấy tờ.")


CAM_NANG_URL = "/cam-nang-mua-chung-cu/"
CAM_NANG_PDF = "/assets/files/cam-nang-mua-chung-cu-lan-dau-hoang-lan.pdf"


def cam_nang_box(small=False):
    """Khối mời tải cẩm nang PDF (trang chủ, cuối bài viết)."""
    return f"""<div class="cn-box{' small' if small else ''}"><img src="/assets/img/cam-nang-bia.jpg" alt="Bìa cẩm nang mua chung cư lần đầu" loading="lazy">
<div><span class="eyebrow">Tài liệu miễn phí</span><h3>Cẩm nang mua chung cư lần đầu (PDF, 9 trang)</h3>
<p>Lộ trình 6 bước, bảng giá tham khảo tháng {GIA['thang']} và các checklist in ra mang theo khi đi xem nhà, kiểm tra pháp lý, đặt cọc.</p>
<a class="btn" href="{CAM_NANG_URL}">Nhận cẩm nang miễn phí</a></div></div>"""


def build_cam_nang():
    body = f"""
<section class="page-head"><div class="wrap"><nav class="crumbs"><a href="/">Trang chủ</a> / Cẩm nang mua chung cư</nav>
<span class="eyebrow">Tài liệu miễn phí</span><h1>Cẩm nang mua chung cư lần đầu</h1>
<p class="lead-text">File PDF 9 trang Hoàng Lan soạn cho người mua căn hộ đầu tiên ở Nam Từ Liêm, Cầu Giấy. Để lại tên và số Zalo để tải về.</p></div></section>
<section class="section"><div class="wrap lead-grid">
  <div>
    <img class="cn-cover" src="/assets/img/cam-nang-bia.jpg" alt="Bìa cẩm nang mua chung cư lần đầu">
    <h2>Trong cẩm nang có gì</h2>
    <ul class="checks">
      <li>{icon('check')} <span><b>Lộ trình 6 bước</b> từ tính tiền, chọn căn, xem nhà, pháp lý đến đặt cọc, sang tên</span></li>
      <li>{icon('check')} <span><b>Bảng tự tính ngân sách</b> và bảng vay bao nhiêu là vừa sức</span></li>
      <li>{icon('check')} <span><b>Bảng giá tham khảo tháng {GIA['thang']}</b> của {len(GIA['du_an'])} dự án Hoàng Lan theo dõi</span></li>
      <li>{icon('check')} <span><b>Checklist in ra mang theo</b> khi đi xem nhà và kiểm tra pháp lý</span></li>
      <li>{icon('check')} <span><b>8 sai lầm</b> người mua lần đầu hay gặp</span></li>
    </ul>
  </div>
  <form class="form zalo-form" novalidate data-title="Nhận cẩm nang mua chung cư lần đầu" data-download="{CAM_NANG_PDF}">
    <h3>Nhận cẩm nang miễn phí</h3>
    <label>Họ và tên *<input name="Họ tên" required autocomplete="name"></label>
    <label>Số điện thoại / Zalo *<input name="Điện thoại" required inputmode="tel" autocomplete="tel"></label>
    <label>Bạn đang tìm căn khoảng bao nhiêu?<select name="Ngân sách"><option value="">Chưa rõ</option><option>Dưới 5 tỷ</option><option>5 – 7 tỷ</option><option>7 – 9 tỷ</option><option>9 – 11 tỷ</option><option>Từ 11 tỷ</option></select></label>
    <button class="btn btn-block" type="submit">Tải cẩm nang (PDF)</button>
    <p class="form-msg" role="status"></p>
    <p class="muted small">Hoàng Lan chỉ dùng số điện thoại để gửi tài liệu và tư vấn khi bạn cần, không chia sẻ cho bên khác.</p>
  </form>
</div></section>"""
    page(CAM_NANG_URL, "Cẩm nang mua chung cư lần đầu (PDF miễn phí)", body, active="tool",
         desc="Tải miễn phí cẩm nang mua chung cư lần đầu của Hoàng Lan: lộ trình 6 bước, bảng giá tham khảo Nam Từ Liêm, Cầu Giấy và checklist xem nhà, pháp lý, đặt cọc.")


def tools_cards():
    t = [("/tien-ich/tinh-lai-vay/", "calc", "Tính lãi vay mua nhà", "Số tiền trả hàng tháng theo dư nợ giảm dần hoặc trả góp đều, có lãi ưu đãi và thả nổi."),
         ("/tien-ich/thue-phi-sang-ten/", "doc", "Ước tính thuế phí sang tên", "Thuế TNCN 2%, lệ phí trước bạ 0,5%, phí công chứng — biết trước tổng chi phí."),
         ("/tien-ich/huong-nha-theo-tuoi/", "compass", "Xem hướng nhà theo tuổi", "Tra cung mệnh theo năm sinh, gợi ý 4 hướng tốt và 4 hướng nên tránh."),
         ("/ban-tin/", "news", "Bản tin chung cư sáng nay", "Tin thị trường căn hộ tổng hợp tự động mỗi sáng lúc 6h.")]
    return "".join(f'<a class="tool" href="{h}"><span class="tool-ic">{icon(i)}</span><h3>{e(n)}</h3><p>{e(d)}</p><span class="link-arrow">Dùng ngay {icon("arrow")}</span></a>' for h, i, n, d in t)


# ---------------------------------------------------------------- trang chủ
def build_home():
    featured = next((p for p in POSTS if p["noi_bat"]), POSTS[0])
    popular = sorted([p for p in POSTS if p["doc_nhieu"]], key=lambda p: p["doc_nhieu"])[:5]
    pop_html = "".join(f'<li><span class="num">{i}</span><div><a href="{p["url"]}">{e(p["tieu_de"])}</a>{meta_line(p)}</div></li>' for i, p in enumerate(popular, 1))
    chips = '<button class="chip active" data-filter="all">Tất cả</button>' + "".join(f'<button class="chip" data-filter="{c["slug"]}">{e(c["ten"])}</button>' for c in CATS)
    latest = "".join(card(p) for p in POSTS[:6])
    trust = "".join(f"<div><b>{e(k)}</b><span>{e(v)}</span></div>" for k, v in SITE.get("tin_cay", []))
    reviews = [p for p in POSTS if p["chuyen_muc"] == REVIEW][:3]
    rv_home = f"""<section class="section"><div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Review dự án</span><h2>Đi xem thực tế, nhận xét thẳng thắn</h2></div>
    <a class="link-arrow" href="/review-du-an/">Xem tất cả review {icon('arrow')}</a></div>
    <div class="grid3">{''.join(card(p) for p in reviews)}</div></div></section>""" if reviews else ""
    body = f"""
<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <span class="eyebrow">Môi giới căn hộ chung cư · {e(SITE['ten'])}</span>
      <h1>Mua bán, cho thuê căn hộ chung cư <em>Nam Từ Liêm, Cầu Giấy</em></h1>
      <p class="lead-text">Mình là Hoàng Lan, chuyên mua bán và cho thuê căn hộ chung cư khu Nam Từ Liêm, Cầu Giấy. Mình nói thật về từng căn, kiểm tra kỹ pháp lý và giá, rồi đi cùng bạn từ lúc xem nhà đến khi nhận nhà.</p>
      <div class="hero-cta"><a class="btn" href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener">Nhắn Zalo cho Hoàng Lan</a><a class="btn btn-ghost" href="#tu-van">Đặt lịch xem nhà</a></div>
      <ul class="hero-points">
        <li>{icon('check')} Chuyên Nam Từ Liêm, Cầu Giấy</li>
        <li>{icon('check')} Kiểm tra pháp lý trước khi đặt cọc</li>
        <li>{icon('check')} Tư vấn 1-1 miễn phí</li>
      </ul>
    </div>
    <div class="hero-img"><img src="/assets/img/lan%201.jpg" alt="Hoàng Lan – môi giới căn hộ chung cư Nam Từ Liêm, Cầu Giấy" style="object-position:50% 69%" fetchpriority="high"></div>
  </div>
  <div class="wrap trust">{trust}</div>
  <div class="wrap paths">
    <a class="path" href="/chuyen-muc/kinh-nghiem-mua/"><span class="tool-ic">{icon('key')}</span><div><h3>Tôi đang tìm mua căn hộ</h3><p>Chọn căn, kiểm tra pháp lý, đặt cọc an toàn, vay ngân hàng.</p></div>{icon('arrow')}</a>
    <a class="path" href="/ky-gui-can-ho/"><span class="tool-ic">{icon('home')}</span><div><h3>Tôi muốn bán / cho thuê căn hộ</h3><p>Ký gửi căn hộ, Hoàng Lan định giá và tìm khách giúp bạn.</p></div>{icon('arrow')}</a>
  </div>
</section>

{can_home()}

{gia_home()}

{rv_home}

{video_home()}

<section class="section alt" id="bai-moi">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Kiến thức mua bán</span><h2>Kiến thức bạn cần, đúng lúc bạn cần</h2></div>
    <a class="link-arrow" href="/bai-viet/">Xem tất cả bài viết {icon('arrow')}</a></div>
    <div class="chips">{chips}</div>
    <div class="grid3 filterable">{latest}</div>
  </div>
</section>

{khach_home()}

<section class="section alt"><div class="wrap">{cam_nang_box()}</div></section>

<section class="section">
  <div class="wrap">
    <div class="sec-head"><div><span class="eyebrow">Công cụ miễn phí</span><h2>Tính trước — quyết định chắc chắn hơn</h2></div></div>
    <div class="tools">{tools_cards()}</div>
  </div>
</section>

{lead_form()}
{author_box()}"""
    social = [SITE[k] for k in ("facebook", "youtube", "tiktok", "google_maps") if SITE.get(k)]
    agent = {"@context": "https://schema.org", "@type": "RealEstateAgent", "name": SITE["ten"],
             "url": SITE["url"] + "/", "telephone": "+84" + SITE["zalo"].lstrip("0"), "email": SITE["email"],
             "image": f"{SITE['url']}/assets/img/tac-gia.jpg", "description": SITE["mo_ta"],
             "address": {"@type": "PostalAddress", "addressLocality": "Hà Nội", "addressCountry": "VN"},
             "areaServed": [{"@type": "AdministrativeArea", "name": f"{k}, Hà Nội"} for k in ("Nam Từ Liêm", "Cầu Giấy")]}
    if social:
        agent["sameAs"] = social
    page("/", f"Mua bán, cho thuê chung cư Nam Từ Liêm, Cầu Giấy – {SITE['ten']}", body,
         extra_head=f'<script type="application/ld+json">{json.dumps(agent, ensure_ascii=False)}</script>')


# ---------------------------------------------------------------- bài viết
def review_cta(p):
    ten = e(p.get("du_an") or "dự án này")
    return f"""<div class="cta-box"><div><h3>Muốn đi xem căn hộ tại {ten}?</h3><p>Hoàng Lan dẫn xem căn thực tế, gửi ảnh, video và bảng giá các căn đang bán.</p></div>
      <div class="cta-btns"><a class="btn" href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener">Nhắn Zalo</a><a class="btn btn-ghost" href="/#tu-van">Đặt lịch xem nhà</a></div></div>"""


def build_posts():
    for p in POSTS:
        c = CAT[p["chuyen_muc"]]
        toc = "".join(f'<li><a href="#{t["id"]}">{e(t["name"])}</a></li>' for t in p["toc"])
        is_rv = p["chuyen_muc"] == REVIEW
        related = [x for x in POSTS if x["chuyen_muc"] == p["chuyen_muc"] and x is not p]
        related += [x for x in POSTS if x not in related and x is not p]
        rel = "".join(card(x) for x in related[:3])
        ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": p["tieu_de"],
                         "datePublished": p["ngay"], "author": {"@type": "Person", "name": SITE["ten"]},
                         "image": f"{SITE['url']}/assets/img/{p['anh']}"}, ensure_ascii=False)
        body = f"""
<article class="post">
  <header class="post-head wrap-narrow">
    <nav class="crumbs"><a href="/">Trang chủ</a> / <a href="{cat_url(c['slug'])}">{e(c['ten'])}</a></nav>
    <h1>{e(p['tieu_de'])}</h1>
    <p class="post-sum">{e(p['tom_tat'])}</p>
    <div class="byline"><img src="/assets/img/tac-gia.jpg" alt=""><span><b>{e(SITE['ten'])}</b>{meta_line(p)}</span></div>
  </header>
  <figure class="post-cover wrap"><img src="/assets/img/{p['anh']}" alt="{e(p['tieu_de'])}"></figure>
  <div class="wrap post-grid">
    <aside class="toc"><b>Nội dung bài viết</b><ol>{toc}</ol></aside>
    <div class="prose">{review_info(p) if is_rv else ''}{p['html']}
      {review_cta(p) if is_rv else (cam_nang_box(True) if p["chuyen_muc"] != "kinh-nghiem-ban" else '') + '<div class="cta-box"><div><h3>Bạn cần người xem giúp căn hộ cụ thể?</h3><p>Gửi thông tin, Hoàng Lan sẽ gọi lại tư vấn miễn phí.</p></div><a class="btn" href="/#tu-van">Nhận tư vấn</a></div>'}
    </div>
  </div>
</article>
<section class="section alt"><div class="wrap"><div class="sec-head"><div><span class="eyebrow">Đọc tiếp</span><h2>Bài viết liên quan</h2></div></div><div class="grid3">{rel}</div></div></section>"""
        page(p["url"], p["tieu_de"], body, desc=p["tom_tat"], active="review" if is_rv else "cat", image=p["anh"],
             extra_head=f'<script type="application/ld+json">{ld}</script>')


def build_listing():
    chips = '<button class="chip active" data-filter="all">Tất cả</button>' + "".join(f'<button class="chip" data-filter="{c["slug"]}">{e(c["ten"])}</button>' for c in CATS)
    body = f"""<section class="page-head"><div class="wrap"><span class="eyebrow">Thư viện kiến thức</span><h1>Tất cả bài viết</h1><p>{len(POSTS)} bài viết về mua, bán, pháp lý, tài chính và cải tạo căn hộ.</p></div></section>
<section class="section"><div class="wrap"><div class="chips">{chips}</div><div class="grid3 filterable">{''.join(card(p) for p in POSTS)}</div></div></section>"""
    page("/bai-viet/", "Tất cả bài viết", body, active="cat")
    build_review_page()
    for c in CATS:
        if c["slug"] == REVIEW:
            continue
        ps = [p for p in POSTS if p["chuyen_muc"] == c["slug"]]
        others = "".join(f'<a class="chip{" active" if x is c else ""}" href="{cat_url(x["slug"])}">{e(x["ten"])}</a>' for x in CATS)
        cards = "".join(card(p) for p in ps) or '<p>Chuyên mục đang được cập nhật bài viết.</p>'
        body = f"""<section class="page-head"><div class="wrap"><span class="eyebrow">Chuyên mục</span><h1>{e(c['ten'])}</h1><p>{e(c['mo_ta'])}</p></div></section>
<section class="section"><div class="wrap"><div class="chips">{others}</div><div class="grid3">{cards}</div></div></section>{lead_form()}"""
        page(f"/chuyen-muc/{c['slug']}/", c["ten"], body, desc=c["mo_ta"], active="cat")


def build_review_page():
    c = CAT[REVIEW]
    ps = [p for p in POSTS if p["chuyen_muc"] == REVIEW]
    items = "".join(review_item(p) for p in ps) or '<p>Bài review đầu tiên sắp lên, bạn quay lại sau nhé.</p>'
    body = f"""<section class="page-head"><div class="wrap"><nav class="crumbs"><a href="/">Trang chủ</a> / Review dự án</nav>
<span class="eyebrow">Review dự án</span><h1>Review dự án chung cư Hà Nội</h1><p>{e(c['mo_ta'])}</p></div></section>
<section class="section"><div class="wrap rv-layout">
  <div class="rv-list">{items}</div>
  <aside class="cta-box small rv-side"><div><h3>Cần review một dự án khác?</h3><p>Nhắn tên dự án hoặc căn bạn đang xem, Hoàng Lan sẽ đi xem thực tế và nhận xét thẳng thắn giúp bạn.</p></div>
  <a class="btn" href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener">Nhắn Zalo</a></aside>
</div></section>{lead_form("Muốn đi xem căn hộ thực tế? Để lại thông tin nhé")}"""
    page(f"/{REVIEW}/", "Review dự án chung cư Hà Nội", body, desc=c["mo_ta"], active="review")


# ---------------------------------------------------------------- trang tĩnh
def build_static():
    about = f"""<section class="page-head"><div class="wrap"><span class="eyebrow">Giới thiệu</span><h1>Xin chào, mình là Hoàng Lan</h1></div></section>
<section class="section"><div class="wrap author-grid about">
  <img src="/assets/img/tac-gia.jpg" alt="Hoàng Lan – môi giới căn hộ chung cư Nam Từ Liêm, Cầu Giấy">
  <div class="prose">
    <p>Mình sinh năm 1989, quê Phú Thọ, và đã có hơn 10 năm làm kinh doanh. Hiện mình chuyên mua bán và cho thuê căn hộ chung cư khu <b>Nam Từ Liêm và Cầu Giấy</b>. Với mình, bán được hàng chưa phải là xong việc. Xong việc là khi khách thấy mình chọn đúng.</p>
    <p><b>Hơn 5 năm bán hàng thời trang</b> dạy mình biết lắng nghe. Mỗi người một gu, một nhu cầu, và việc của người bán là hiểu điều đó trước khi giới thiệu bất cứ thứ gì.</p>
    <p><b>Gần 5 năm kinh doanh ô tô</b>, mình đã tư vấn và bàn giao vài trăm chiếc xe Toyota, MG và KIA. Một chiếc xe là khoản tiền lớn của cả nhà, nên mình quen với việc so sánh kỹ, nói rõ từng khoản chi phí, lo trọn thủ tục và vẫn hỗ trợ khách sau khi nhận xe.</p>
    <p><b>Gần 2 năm môi giới bất động sản</b>, mình mang theo đúng cách làm ấy vào quyết định còn lớn hơn: mua, bán hay thuê một căn hộ.</p>
    <p class="cert-line">Chứng chỉ hành nghề môi giới bất động sản số <b>NA-3512</b> do Sở Xây dựng Nghệ An cấp ngày 30/12/2025.</p>
    <h2>Khi làm việc với mình, bạn sẽ được:</h2>
    <ul>
      <li>Nghe thật về căn hộ, cả ưu điểm lẫn điểm chưa tốt</li>
      <li>Kiểm tra rõ pháp lý và giá trước khi xuống tiền</li>
      <li>Đi xem nhà cùng, hỗ trợ từ đặt cọc đến sang tên hoặc ký hợp đồng thuê</li>
    </ul>
    <p>Bạn đang tìm mua, bán hay thuê căn hộ ở Nam Từ Liêm, Cầu Giấy? Cứ nhắn cho mình, kể cả khi bạn mới chỉ đang tìm hiểu.</p>
    {('<p>Bạn cũng có thể theo dõi mình trên ' + socials_links(', ') + '.</p>') if socials_links(', ') else ''}
  </div></div></section>
{gallery()}
{lead_form()}"""
    page("/gioi-thieu/", "Giới thiệu", about, active="about")

    contact = f"""<section class="page-head"><div class="wrap"><span class="eyebrow">Liên hệ</span><h1>Kết nối với Hoàng Lan</h1><p>Gọi, nhắn Zalo hoặc để lại thông tin — mình phản hồi trong ngày làm việc.</p></div></section>
<section class="section"><div class="wrap contact-cards">
  <a class="tool" href="tel:{SITE['zalo']}"><span class="tool-ic">{icon('phone')}</span><h3>Hotline</h3><p>{e(SITE['dien_thoai'])}</p></a>
  <a class="tool" href="https://zalo.me/{SITE['zalo']}" target="_blank" rel="noopener"><span class="tool-ic">{icon('news')}</span><h3>Zalo</h3><p>{e(SITE['dien_thoai'])}</p></a>
  <a class="tool" href="mailto:{SITE['email']}"><span class="tool-ic">{icon('doc')}</span><h3>Email</h3><p>{e(SITE['email'])}</p></a>
</div></section>{lead_form()}"""
    page("/lien-he/", "Liên hệ", contact, active="contact")

    page("/404.html", "Không tìm thấy trang", """<section class="page-head center"><div class="wrap"><h1>Ôi, trang này không tồn tại</h1><p>Có thể đường dẫn đã thay đổi.</p><p><a class="btn" href="/">Về trang chủ</a></p></div></section>""", noindex=True)

    tools = f"""<section class="page-head"><div class="wrap"><span class="eyebrow">Tiện ích</span><h1>Công cụ miễn phí</h1><p>Tính toán nhanh trước khi mua, bán căn hộ.</p></div></section>
<section class="section"><div class="wrap tools">{tools_cards()}</div></section>"""
    page("/tien-ich/", "Tiện ích", tools, active="tool")

    loan = """<section class="page-head"><div class="wrap"><span class="eyebrow">Tiện ích</span><h1>Tính lãi vay mua nhà</h1><p>Nhập khoản vay để xem số tiền phải trả hàng tháng.</p></div></section>
<section class="section"><div class="wrap calc" id="calc-loan">
  <form class="form calc-form">
    <label>Số tiền vay (triệu đồng)<input type="number" name="vay" value="2000" min="1"></label>
    <label>Thời hạn vay (năm)<input type="number" name="nam" value="20" min="1" max="35"></label>
    <div class="row2"><label>Lãi ưu đãi (%/năm)<input type="number" step="0.1" name="ls1" value="6.5"></label>
    <label>Số tháng ưu đãi<input type="number" name="thang_ud" value="12" min="0"></label></div>
    <label>Lãi sau ưu đãi (%/năm)<input type="number" step="0.1" name="ls2" value="10"></label>
    <label>Cách trả nợ<select name="kieu"><option value="giam">Dư nợ giảm dần (gốc đều)</option><option value="deu">Trả góp đều hàng tháng</option></select></label>
  </form>
  <div class="calc-out"><div class="kpis"></div><div class="table-wrap"><table class="sched"></table></div></div>
</div></section>"""
    page("/tien-ich/tinh-lai-vay/", "Tính lãi vay mua nhà", loan, active="tool", desc="Công cụ tính số tiền trả nợ hàng tháng khi vay mua căn hộ, có lãi suất ưu đãi và thả nổi.")

    tax = """<section class="page-head"><div class="wrap"><span class="eyebrow">Tiện ích</span><h1>Ước tính thuế phí sang tên căn hộ</h1><p>Áp dụng cho cá nhân mua bán căn hộ đã có sổ, theo quy định hiện hành năm 2026.</p></div></section>
<section class="section"><div class="wrap calc" id="calc-tax">
  <form class="form calc-form">
    <label>Giá trị hợp đồng (triệu đồng)<input type="number" name="gia" value="4000" min="1"></label>
    <label class="check"><input type="checkbox" name="mien"> Bên bán thuộc diện miễn thuế TNCN (ví dụ: nhà ở duy nhất)</label>
  </form>
  <div class="calc-out"><div class="kpis"></div><div class="table-wrap"><table class="sched"></table></div>
  <p class="note">Thuế TNCN 2% giá chuyển nhượng (Luật Thuế TNCN 2025, hiệu lực 01/7/2026); lệ phí trước bạ 0,5%; phí công chứng theo Thông tư 257/2016/TT-BTC, chưa gồm thù lao công chứng. Kết quả chỉ để tham khảo.</p></div>
</div></section>"""
    page("/tien-ich/thue-phi-sang-ten/", "Ước tính thuế phí sang tên căn hộ", tax, active="tool", desc="Tính nhanh thuế TNCN, lệ phí trước bạ và phí công chứng khi mua bán căn hộ chung cư năm 2026.")

    huong = """<section class="page-head"><div class="wrap"><span class="eyebrow">Tiện ích</span><h1>Xem hướng nhà theo tuổi</h1><p>Tra cung mệnh Bát trạch theo năm sinh âm lịch của gia chủ.</p></div></section>
<section class="section"><div class="wrap calc" id="calc-huong">
  <form class="form calc-form">
    <label>Năm sinh (âm lịch)<input type="number" name="nam" value="1990" min="1920" max="2030"></label>
    <label>Giới tính<select name="gt"><option value="nam">Nam</option><option value="nu">Nữ</option></select></label>
    <p class="note">Nếu bạn sinh trước Tết Nguyên đán, hãy nhập năm dương lịch trừ đi 1.</p>
  </form>
  <div class="calc-out"></div>
</div></section>"""
    page("/tien-ich/huong-nha-theo-tuoi/", "Xem hướng nhà theo tuổi", huong, active="tool", desc="Xem cung mệnh, hướng tốt và hướng xấu của căn hộ theo năm sinh gia chủ.")


# ---------------------------------------------------------------- bản tin
TINH_KHAC = ["tp.hcm", "tphcm", "saigon", "tp hcm", "hồ chí minh", "sài gòn", "thủ đức", "đà nẵng", "hải phòng", "gia lai", "quy nhơn",
             "bình dương", "đồng nai", "khánh hòa", "nha trang", "bắc ninh", "hưng yên", "quảng ninh", "hạ long", "cần thơ",
             "long an", "bà rịa", "vũng tàu", "thanh hóa", "nghệ an", "huế", "quảng nam", "quảng ngãi", "lâm đồng", "đà lạt",
             "phan thiết", "bình thuận", "phú quốc", "kiên giang", "thái nguyên", "vĩnh phúc", "hải dương", "nam định",
             "ninh bình", "bình định", "tây ninh", "đắk lắk", "phú yên", "an giang", "hà tĩnh", "quảng trị", "bắc giang",
             "thái bình", "hà nam", "phú thọ"]


def loc_tin(tin):
    """Bỏ tin tỉnh khác (không nhắc Hà Nội) và tin trùng nhau (cùng một sự kiện nhiều báo đăng)."""
    def words(s):
        return set(re.findall(r"\w+", s.lower()))

    def nums(s):
        return {n for n in re.findall(r"\d[\d.,]*\d", s) if len(n) >= 4}
    keep = []
    for t in tin:
        s = (t["tieu_de"] + " " + t.get("tom_tat", "")).lower()
        if "hà nội" not in s and any(k in s for k in TINH_KHAC):
            continue
        w, n = words(t["tieu_de"]), nums(t["tieu_de"])
        if any(len(w & words(k["tieu_de"])) / max(1, len(w | words(k["tieu_de"]))) >= 0.4 or (n & nums(k["tieu_de"]))
               for k in keep):
            continue
        keep.append(t)
    return keep


def build_news():
    files = sorted(glob.glob(os.path.join(SRC, "data/ban-tin/*.json")), reverse=True)
    days = [json.load(open(f, encoding="utf-8")) for f in files[:30]]
    for d in days:
        d["tin"] = loc_tin(d["tin"])
    archive = "".join(f'<li><a href="/ban-tin/{d["ngay"]}/">Bản tin {datetime.date.fromisoformat(d["ngay"]).strftime("%d/%m/%Y")}</a> <span class="meta">{len(d["tin"])} tin</span></li>' for d in days[:10])

    THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]

    def news_li(t):
        tags = "".join(f'<span class="tag">{e(x)}</span>' for x in t.get("the", []))
        return (f'<li><a href="{e(t["link"])}" target="_blank" rel="noopener nofollow">{e(t["tieu_de"])}</a>'
                f'<span class="meta">{e(t["nguon"])} · {e(t.get("gio", ""))}</span>'
                f'{"<p>" + e(t["tom_tat"]) + "</p>" if t.get("tom_tat") else ""}'
                f'{"<div class=news-tags>" + tags + "</div>" if tags else ""}</li>')

    def tt_box(d):
        tt = d.get("thi_truong")
        if not tt:
            return ""
        def f(v):
            if v is None:
                return "–"
            return (f"{v:,.0f}" if v >= 1000 else f"{v:,.2f}".rstrip("0").rstrip(".")).replace(",", "X").replace(".", ",").replace("X", ".")
        rows = "".join(f"<tr><td>{e(r[0])}<small>{e(r[3])}</small></td><td>{f(r[1])}</td><td>{f(r[2])}</td></tr>" for r in tt["bang"])
        return f"""<div class="tt-box"><span class="eyebrow">Vàng, tỷ giá</span><table><tr><th></th><th>Mua</th><th>Bán</th></tr>{rows}</table>
<p class="meta">Nguồn: {e(", ".join(tt["nguon"]))} · lấy lúc {e(tt.get("luc", ""))}</p></div>"""

    def news_body(d, is_today):
        day = datetime.date.fromisoformat(d["ngay"])
        dd = day.strftime("%d/%m/%Y")
        luc = d.get("tao_luc", "")[11:16]
        loc = f' · lọc {len(d["tin"])}/{d["tong_tin"]} tin trong 36 giờ' if d.get("tong_tin") else ""
        top, more = d["tin"][:7], d["tin"][7:]
        sec = f'<div class="news-group"><h2>Tin đáng đọc</h2><ol class="news-list news-top">{"".join(news_li(x) for x in top)}</ol></div>'
        if more:
            sec += f'<div class="news-group"><h2>Thêm {len(more)} tin liên quan</h2><ul class="news-list">{"".join(news_li(x) for x in more)}</ul></div>'
        url = f'{SITE["url"]}/ban-tin/' + ("" if is_today else f'{d["ngay"]}/')
        share = (f'<div class="share"><button class="btn btn-ghost copy-link" data-url="{url}">Chép link gửi bạn bè</button>'
                 f'<a class="btn btn-ghost" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={urllib.parse.quote(url, safe="")}">Chia sẻ Facebook</a></div>')
        return f"""<section class="page-head"><div class="wrap"><span class="eyebrow">Bản tin sáng</span><h1>{'Bản tin chung cư Hà Nội sáng nay' if is_today else f'Bản tin chung cư ngày {dd}'}</h1>
<p class="news-date">{THU[day.weekday()]}, {dd}{f' · cập nhật {luc}' if luc else ''}{loc}</p>
<p>Tự động tổng hợp lúc 6h sáng từ VnExpress, CafeF, Dân trí, Tuổi Trẻ, Thanh Niên, VietnamNet, chấm điểm theo mức liên quan tới chung cư Hà Nội. Bấm vào tiêu đề để đọc bài gốc.</p>{share}</div></section>
<section class="section"><div class="wrap news-grid"><div>{sec}</div>
<aside class="popular">{tt_box(d)}<div class="cta-box small"><div><h3>Muốn biết tin này ảnh hưởng gì tới căn hộ bạn định mua, bán?</h3><p>Xem <a href="{GIA_URL}">giá chung cư tháng này</a> hoặc hỏi trực tiếp Hoàng Lan.</p></div><a class="btn" href="/#tu-van">Hỏi Hoàng Lan</a></div>
<span class="eyebrow" style="margin-top:24px;display:block">Các ngày trước</span><ul class="archive">{archive}</ul></aside></div></section>"""

    if not days:
        body = """<section class="page-head"><div class="wrap"><span class="eyebrow">Bản tin chung cư sáng nay</span><h1>Bản tin đang được chuẩn bị</h1><p>Bản tin được tổng hợp tự động lúc 6h sáng mỗi ngày. Bạn quay lại sau nhé!</p></div></section>"""
        page("/ban-tin/", "Bản tin chung cư sáng nay", body, active="news")
        return
    # Bản tin chỉ là link sang báo khác nên không cho Google lập chỉ mục (tránh bị coi là nội dung sơ sài)
    page("/ban-tin/", "Bản tin chung cư sáng nay", news_body(days[0], True), active="news", noindex=True,
         desc="Bản tin thị trường căn hộ chung cư Hà Nội, tổng hợp tự động mỗi sáng.")
    for d in days:
        page(f"/ban-tin/{d['ngay']}/", f"Bản tin chung cư {d['ngay']}", news_body(d, False), active="news", noindex=True)

    # Trang gợi ý content nội bộ — không hiện trên Google
    blocks = ""
    for d in days[:7]:
        dd = datetime.date.fromisoformat(d["ngay"]).strftime("%d/%m/%Y")
        ideas = "".join(f"""<div class="idea"><span class="tag">{e(i.get('dinh_dang',''))}</span><h3>{e(i['tieu_de'])}</h3>
<p><b>Hook 3 giây:</b> {e(i.get('hook',''))}</p><p><b>Góc khai thác:</b> {e(i.get('goc',''))}</p>
<p><b>CTA:</b> {e(i.get('cta',''))}</p>{f'<p class="meta">Từ tin: <a href="{e(i["link"])}" target="_blank" rel="noopener">{e(i.get("nguon_tin",""))}</a></p>' if i.get('link') else ''}</div>""" for i in d.get("y_tuong", []))
        blocks += f'<h2>Ngày {dd}</h2><div class="ideas">{ideas or "<p>Chưa có gợi ý.</p>"}</div>'
    body = f"""<section class="page-head"><div class="wrap"><span class="eyebrow">Trang nội bộ – không hiện trên Google</span><h1>Gợi ý content & video hôm nay</h1><p>Ý tưởng TikTok, YouTube, Fanpage dựa trên tin tức trong ngày. Cập nhật tự động lúc 6h sáng.</p></div></section>
<section class="section"><div class="wrap">{blocks}</div></section>"""
    page("/ban-tin/y-tuong/", "Gợi ý content hôm nay", body, noindex=True)


# ---------------------------------------------------------------- SEO
def build_seo():
    urls = ["/", "/gioi-thieu/", "/bai-viet/", "/tien-ich/", "/tien-ich/tinh-lai-vay/", "/tien-ich/thue-phi-sang-ten/",
            "/tien-ich/huong-nha-theo-tuoi/", "/lien-he/", "/can-ho-dang-ban-cho-thue/", "/ky-gui-can-ho/", "/gia-chung-cu/", "/cam-nang-mua-chung-cu/"] + [gia_url(d) for d in GIA["du_an"]] + [cat_url(c["slug"]) for c in CATS] + [p["url"] for p in POSTS]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
        "".join(f"  <url><loc>{SITE['url']}{x}</loc></url>\n" for x in urls) + "</urlset>\n"
    write("/sitemap.xml", xml)
    write("/robots.txt", f"User-agent: *\nDisallow: /ban-tin/y-tuong/\nSitemap: {SITE['url']}/sitemap.xml\n")
    write("/CNAME", SITE["ten_mien"] + "\n")
    write("/.nojekyll", "")
    # File xác minh Google Search Console (googleXXXX.html) chị Lan tải lên thư mục gốc repo
    for f in glob.glob(os.path.join(ROOT, "google*.html")):
        shutil.copy(f, os.path.join(OUT, os.path.basename(f)))


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(SRC, "assets"), os.path.join(OUT, "assets"))
    build_home(); build_can(); build_gia(); build_ky_gui(); build_cam_nang(); build_posts(); build_listing(); build_static(); build_news(); build_seo()
    n = sum(len(f) for _, _, f in os.walk(OUT))
    print(f"Đã build {len(POSTS)} bài viết, tổng {n} file vào {OUT}")


if __name__ == "__main__":
    main()
