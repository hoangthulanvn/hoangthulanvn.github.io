"""Tạo file PDF "Cẩm nang mua chung cư lần đầu" từ dữ liệu web.

Chạy:  python scripts/cam_nang_pdf.py /đường/dẫn/thư/mục/font
Cần: google-chrome (headless), gói qrcode, font Be Vietnam Pro + Lora (tải từ github.com/google/fonts).
Kết quả: src/assets/files/cam-nang-mua-chung-cu-lan-dau-hoang-lan.pdf
Mỗi tháng sau khi cập nhật gia-chung-cu.json có thể chạy lại để bảng giá trong cẩm nang mới theo.
"""
import base64, io, json, os, statistics as st, subprocess, sys, tempfile
import qrcode

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = sys.argv[1] if len(sys.argv) > 1 else "/tmp/cn/fonts"
SITE = json.load(open(f"{ROOT}/src/data/site.json"))
GIA = json.load(open(f"{ROOT}/src/data/gia-chung-cu.json"))
OUT = f"{ROOT}/src/assets/files/cam-nang-mua-chung-cu-lan-dau-hoang-lan.pdf"


def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()


def qr(url):
    buf = io.BytesIO()
    qrcode.make(url, box_size=8, border=1).save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def so(x):
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return s.replace(".", ",")


def gia_rows():
    rows = ""
    for p in GIA["du_an"]:
        dg = so(round(st.median(x[2] / x[0] * 1000 for x in p["ban"]), 1))
        cells = []
        for pn in (2, 3):
            b = [x for x in p["ban"] if x[1] == pn]
            t = [x for x in p["thue"] if x[1] == pn]
            ban = f"{so(min(x[2] for x in b))} – {so(max(x[2] for x in b))} tỷ" if b else "–"
            thue = f"{so(min(x[2] for x in t))} – {so(max(x[2] for x in t))} tr" if t else "–"
            cells += [ban, thue]
        rows += f"<tr><td><b>{p['ten']}</b><br><small>{p.get('quan', '')}</small></td><td>{cells[0]}</td><td>{cells[2]}</td><td>{dg} tr/m²</td><td>{cells[1]}</td><td>{cells[3]}</td></tr>"
    return rows


def vay_rows(lai=9.0, nam=20):
    r, n, rows = lai / 1200, nam * 12, ""
    for v in (2, 3, 4):
        m = v * 1e9 * r / (1 - (1 + r) ** -n)
        rows += f"<tr><td>{v} tỷ</td><td>{m / 1e6:.1f} tr</td><td>{m / 0.4 / 1e6:.0f} tr</td></tr>".replace(".", ",")
    return rows


def box(items):
    return "<ul class='cb'>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


phone, zalo, url = SITE["dien_thoai"], SITE["zalo"], SITE["url"]
cover = b64(f"{ROOT}/src/assets/img/sudico/hoang-lan-tai-sudico.jpg", "image/jpeg")
avatar = b64(f"{ROOT}/src/assets/img/tac-gia.jpg", "image/jpeg")
q_zalo, q_web = qr(f"https://zalo.me/{zalo}"), qr(f"{url}/gia-chung-cu/")
font_css = "".join(
    f"@font-face{{font-family:'{fam}';src:url('{b64(os.path.join(FONTS, f), 'font/ttf')}');font-weight:{w}}}"
    for fam, f, w in [("BVP", "BeVietnamPro-Regular.ttf", 400), ("BVP", "BeVietnamPro-SemiBold.ttf", 600),
                      ("BVP", "BeVietnamPro-Bold.ttf", 700), ("Lora", "Lora.ttf", "400 700")])
thang = GIA["thang"]

html = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><style>
{font_css}
@page{{size:A4;margin:16mm 16mm 18mm}}
@page:first{{margin:0}}
*{{box-sizing:border-box}}
body{{font-family:BVP,sans-serif;font-size:11.2pt;line-height:1.6;color:#1f2a24;margin:0}}
h1,h2,h3{{font-family:Lora,serif;color:#0B5D3B;line-height:1.25;margin:0 0 6pt}}
h2{{font-size:19pt;margin-top:2pt}} h3{{font-size:12.5pt;margin-top:12pt}}
p{{margin:0 0 7pt}} small{{color:#5b6b62}}
.page{{page-break-after:always}}
.kicker{{display:inline-block;background:#E7F2EC;color:#0B5D3B;font-weight:700;font-size:8.5pt;letter-spacing:.06em;text-transform:uppercase;padding:3pt 8pt;border-radius:20pt;margin-bottom:6pt}}
.cover{{height:297mm;position:relative;background:#0B5D3B;color:#fff;overflow:hidden}}
.cover img.bg{{width:100%;height:150mm;object-fit:cover;object-position:center 15%;display:block}}
.cover .in{{padding:12mm 16mm}}
.cover h1{{color:#fff;font-size:32pt;margin:4mm 0}}
.cover .sub{{font-size:13pt;opacity:.92;max-width:150mm}}
.cover .tag{{background:#F2B33D;color:#0B3B26;font-weight:700;padding:4pt 10pt;border-radius:20pt;font-size:9.5pt}}
.cover .who{{position:absolute;left:16mm;right:16mm;bottom:14mm;display:flex;align-items:center;gap:12pt;border-top:1px solid rgba(255,255,255,.3);padding-top:9mm}}
.cover .who img{{width:44pt;height:44pt;border-radius:50%;object-fit:cover;border:2px solid #fff}}
.cover .who b{{font-size:13pt}}
.note{{background:#FFF6E3;border-left:4px solid #F2B33D;padding:8pt 11pt;margin:9pt 0;border-radius:0 6pt 6pt 0}}
.tip{{background:#E7F2EC;border-left:4px solid #0B5D3B;padding:8pt 11pt;margin:9pt 0;border-radius:0 6pt 6pt 0}}
ul,ol{{margin:0 0 8pt;padding-left:15pt}} li{{margin-bottom:3pt}}
ul.cb{{list-style:none;padding-left:0}} ul.cb li{{padding-left:17pt;position:relative}}
ul.cb li:before{{content:"";position:absolute;left:0;top:3pt;width:9pt;height:9pt;border:1.4px solid #0B5D3B;border-radius:2pt}}
table{{width:100%;border-collapse:collapse;margin:6pt 0 9pt;font-size:9.6pt}}
th{{background:#0B5D3B;color:#fff;text-align:left;padding:5pt 6pt;font-weight:600}}
td{{border-bottom:1px solid #dfe7e2;padding:5pt 6pt;vertical-align:top}}
tr:nth-child(even) td{{background:#F6FAF7}}
.fill td{{height:15pt}} .fill td:first-child{{width:62%}}
.road{{display:grid;grid-template-columns:1fr 1fr;gap:8pt;margin-top:8pt}}
.road div{{border:1px solid #cfe0d6;border-radius:8pt;padding:9pt 11pt;break-inside:avoid}}
.road b.n{{display:inline-block;width:20pt;height:20pt;border-radius:50%;background:#0B5D3B;color:#fff;text-align:center;line-height:20pt;margin-right:6pt}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:14pt}}
.foot{{position:fixed;bottom:-11mm;left:0;right:0;font-size:8pt;color:#6b7a71;display:flex;justify-content:space-between;border-top:1px solid #dfe7e2;padding-top:3pt}}
.last{{text-align:center}} .last .qr{{display:flex;justify-content:center;gap:36pt;margin:14pt 0}}
.last .qr img{{width:112pt;height:112pt}} .last .qr div{{font-weight:600;font-size:10pt}}
.avoid{{break-inside:avoid}}
</style></head><body>

<section class="cover page">
<img class="bg" src="{cover}" alt="">
<div class="in">
<span class="tag">Tài liệu miễn phí · Cập nhật {thang}</span>
<h1>Cẩm nang mua chung cư lần đầu</h1>
<p class="sub">Lộ trình 6 bước, bảng giá tham khảo và các checklist in ra mang theo, dành cho người mua căn hộ đầu tiên ở Nam Từ Liêm, Cầu Giấy.</p>
</div>
<div class="who"><img src="{avatar}" alt=""><div><b>Hoàng Lan</b><br>Môi giới căn hộ Nam Từ Liêm, Cầu Giấy · Chứng chỉ hành nghề {SITE.get('chung_chi', 'NA-3512')}<br>Zalo/điện thoại {phone} · {SITE['ten_mien']}</div></div>
</section>


<section class="page">
<span class="kicker">Trước khi bắt đầu</span>
<h2>Mua đúng căn quan trọng hơn mua nhanh</h2>
<p>Người mua lần đầu thường không thiếu thông tin. Cái thiếu là <b>thứ tự</b>: nên làm gì trước, việc gì để sau, và việc nào không được bỏ qua. Cẩm nang này gom lại những gì mình vẫn cùng khách đi qua trong mỗi giao dịch, thành 6 bước ngắn gọn kèm checklist để bạn in ra, mang theo khi đi xem nhà và khi làm giấy tờ.</p>
<p>Số liệu giá trong cẩm nang là <b>giá chào bán, chào thuê</b> tổng hợp từ tin rao công khai và các căn chủ nhà gửi mình trong tháng {thang}, không phải giá chốt. Giá cập nhật hằng tháng ở {url.replace('https://', '')}/gia-chung-cu.</p>
<h3>Lộ trình 6 bước</h3>
<div class="road">
<div><b class="n">1</b><b>Tính tiền</b><br>Biết mình mua được căn bao nhiêu, vay bao nhiêu là an toàn.</div>
<div><b class="n">2</b><b>Chọn khu vực, loại căn</b><br>Khoanh vùng dự án hợp ngân sách và nhu cầu 5 năm tới.</div>
<div><b class="n">3</b><b>Đi xem nhà</b><br>Xem đúng cách, ghi chép để so sánh các căn với nhau.</div>
<div><b class="n">4</b><b>Kiểm tra pháp lý</b><br>Sổ, người ký, thế chấp, tranh chấp. Không được vội ở bước này.</div>
<div><b class="n">5</b><b>Đặt cọc, công chứng</b><br>Mọi thỏa thuận phải có trên giấy, tiền đi qua chuyển khoản.</div>
<div><b class="n">6</b><b>Sang tên, nhận nhà</b><br>Nộp thuế phí, nhận bàn giao, chốt điện nước, đổi khóa.</div>
</div>
<div class="tip"><b>Nguyên tắc vàng:</b> tính tiền trước, chọn nhà sau. Rất nhiều người đi xem nhà trước, thích một căn vượt ngân sách, rồi vay quá sức để mua.</div>
</section>

<section class="page">
<span class="kicker">Bước 1</span>
<h2>Tính tiền: mua được căn bao nhiêu?</h2>
<p>Ngồi lại với cả nhà và điền bảng dưới đây. Con số cuối cùng chính là trần ngân sách của bạn.</p>
<table class="fill"><tr><th>Khoản</th><th>Số tiền</th></tr>
<tr><td>Tiền mặt đang có (tiết kiệm, vàng, khoản có thể bán)</td><td></td></tr>
<tr><td>Trừ quỹ dự phòng: ít nhất 6 tháng chi tiêu của gia đình</td><td></td></tr>
<tr><td>Trừ chi phí ngoài giá nhà (xem bảng bên dưới)</td><td></td></tr>
<tr><td><b>= Tiền đối ứng dùng được</b></td><td></td></tr>
<tr><td>Cộng khoản vay an toàn (xem bảng vay)</td><td></td></tr>
<tr><td><b>= Giá căn tối đa nên mua</b></td><td></td></tr></table>
<h3>Vay bao nhiêu là vừa sức?</h3>
<p>Tổng tiền trả nợ mỗi tháng (gốc + lãi của mọi khoản vay) <b>không nên vượt 40% thu nhập ổn định</b> của cả nhà. Có con nhỏ hoặc thu nhập không đều thì nên giữ dưới 30–35%.</p>
<table><tr><th>Số tiền vay</th><th>Trả mỗi tháng (gốc + lãi đều)</th><th>Thu nhập gia đình nên có</th></tr>{vay_rows()}</table>
<p><small>Ví dụ giả định lãi suất 9%/năm, vay 20 năm, trả góp đều. Lãi thực tế tùy ngân hàng và thời điểm, thường có giai đoạn ưu đãi rồi thả nổi. Tự tính với số của bạn tại {url.replace('https://', '')}/tien-ich/tinh-lai-vay.</small></p>
<h3>Các khoản ngoài giá nhà cần để sẵn</h3>
<table><tr><th>Khoản</th><th>Mức tham khảo</th><th>Ai thường trả</th></tr>
<tr><td>Lệ phí trước bạ</td><td>0,5% giá tính lệ phí</td><td>Bên mua</td></tr>
<tr><td>Thuế thu nhập cá nhân</td><td>2% giá chuyển nhượng</td><td>Bên bán (có thể thỏa thuận khác)</td></tr>
<tr><td>Phí công chứng hợp đồng</td><td>Theo biểu phí nhà nước, căn vài tỷ thường khoảng 2–5 triệu</td><td>Thỏa thuận</td></tr>
<tr><td>Sửa sang, nội thất</td><td>Rất khác nhau, căn cũ nên dự trù nhiều hơn</td><td>Bên mua</td></tr>
<tr><td>Phí dịch vụ, gửi xe hằng tháng</td><td>Hỏi ban quản lý từng tòa</td><td>Bên mua</td></tr></table>
</section>

<section class="page">
<span class="kicker">Bước 2</span>
<h2>Chọn khu vực và loại căn</h2>
<p>Trả lời 4 câu này trước khi xem bất kỳ tin rao nào:</p>
{box(["Đi làm, đưa đón con mỗi ngày mất bao lâu thì chấp nhận được?", "Cần gần trường, bệnh viện, chợ, siêu thị đến mức nào?", "Cần mấy phòng ngủ cho bây giờ, và cho 5 năm tới?", "Muốn vào ở ngay, hay chấp nhận chờ dự án xây xong?"])}
<h3>Bảng giá tham khảo tháng {thang}</h3>
<table><tr><th>Dự án</th><th>2PN giá chào</th><th>3PN giá chào</th><th>Đơn giá trung vị</th><th>2PN thuê/tháng</th><th>3PN thuê/tháng</th></tr>{gia_rows()}</table>
<p><small>Nguồn: giá bán từ bảng hàng căn đang bán của Hoàng Lan ngày {GIA["cap_nhat"]}, giá thuê từ tin công khai và căn chủ nhà gửi. Giá chào thường cao hơn giá chốt. Bảng đầy đủ theo diện tích, số căn, lợi suất cho thuê: {url.replace('https://', '')}/gia-chung-cu.</small></p>
<div class="two">
<div class="avoid"><h3>Chung cư đã ở lâu năm</h3><ul><li>Giá/m² mềm hơn, căn thường rộng hơn</li><li>Khu đã đông dân, tiện ích xung quanh đầy đủ</li><li>Cần kiểm tra kỹ thang máy, ống nước, chống thấm</li><li>Thường phải dự trù tiền sửa sang</li></ul></div>
<div class="avoid"><h3>Chung cư mới bàn giao</h3><ul><li>Nội thất, kỹ thuật mới, tiện ích trong tòa</li><li>Giá/m² cao hơn, phí dịch vụ thường cao hơn</li><li>Kiểm tra tình trạng cấp sổ của tòa</li><li>Mua từ chủ đầu tư khi đang xây: cọc không quá 5%</li></ul></div>
</div>
</section>

<section class="page">
<span class="kicker">Bước 3 · Checklist in ra mang theo</span>
<h2>Đi xem nhà: xem bằng cả mắt và tai</h2>
<p>Mang theo trang này cho mỗi căn. Xem ít nhất <b>2 khung giờ khác nhau</b> (sáng và tối) với căn bạn thích nhất.</p>
<p>Căn: ............................................ Tòa/tầng: ............ Diện tích: ........ m² Giá chào: ................</p>
<div class="two">
<div><h3>Trong căn hộ</h3>
{box(["Ánh sáng tự nhiên ở phòng khách và các phòng ngủ", "Tiếng ồn khi đóng hết cửa: đường lớn, thang máy, hàng xóm", "Góc trần, chân tường, quanh cửa sổ: có vết thấm, ố, nứt?", "Mở vòi nước nóng lạnh, giật thử bồn cầu, xem áp lực nước", "Bật thử điều hòa, bình nóng lạnh, bếp, đèn", "Mở hết tủ bếp, tủ âm tường, xem bản lề, mốc", "Ban công, lô gia: lan can chắc, có bị cơi nới?", "Diện tích thực tế khớp với giấy tờ", "Nội thất nào để lại, nội thất nào chủ mang đi"])}</div>
<div><h3>Tòa nhà và xung quanh</h3>
{box(["Đi thử thang máy giờ cao điểm, đợi mất bao lâu?", "Hầm gửi xe: còn chỗ ô tô không, phí bao nhiêu?", "Hỏi ban quản lý: phí dịch vụ/m², các khoản nợ phí của căn", "Hành lang, thoát hiểm, thiết bị chữa cháy", "Rác, mùi, vệ sinh khu chung", "Đi bộ một vòng: chợ, siêu thị, trường, chỗ chơi cho trẻ", "Hỏi cư dân: nước, điện, an ninh, ban quản lý có tốt không"])}
<h3>Ghi chú của bạn</h3><p>.........................................................................<br>.........................................................................<br>.........................................................................</p></div>
</div>
<div class="note"><b>Mẹo:</b> chụp ảnh và quay video từng căn ngay khi xem, đặt tên theo tòa và tầng. Xem đến căn thứ ba là rất dễ nhầm căn nọ với căn kia.</div>
</section>

<section class="page">
<span class="kicker">Bước 4 · Checklist pháp lý</span>
<h2>Kiểm tra pháp lý trước khi đặt cọc</h2>
<p>Căn đẹp đến đâu mà giấy tờ có vấn đề thì cũng thành gánh nặng. Đi qua đủ các điểm sau <b>trước khi đưa tiền cọc</b>:</p>
{box(["<b>Xem sổ hồng bản gốc</b>, không chỉ ảnh chụp. Tên trên sổ trùng căn cước người bán", "Mã căn, tầng, tòa, diện tích trên sổ khớp với căn đi xem", "Xem trang bổ sung của sổ: có ghi thế chấp, xóa thế chấp, thay đổi gì không", "<b>Ai phải ký:</b> tài sản chung vợ chồng thì cả hai cùng ký, hoặc có ủy quyền công chứng", "Căn đang thế chấp ngân hàng: thống nhất ai trả nợ, tiền chuyển vào tài khoản nào, khi nào lấy sổ", "Nhờ văn phòng công chứng <b>tra cứu ngăn chặn</b> (kê biên, tranh chấp) trước khi ký", "Hỏi ban quản lý: căn có nợ phí dịch vụ, điện nước, gửi xe không", "Kiểm tra kinh phí bảo trì 2% đã nộp chưa (với căn mua từ chủ đầu tư)", "Hiện trạng có đục phá, cơi nới, đổi công năng trái phép không", "Giá chốt là <b>bao sang tên</b> hay <b>chưa gồm thuế phí</b>, ghi rõ trên giấy"])}
<h3>Nếu mua căn đang xây (hình thành trong tương lai)</h3>
<ul><li>Chủ đầu tư chỉ được thu tiền cọc <b>không quá 5% giá bán</b> khi dự án đủ điều kiện bán.</li><li>Xem kỹ tiến độ thanh toán, bảo lãnh ngân hàng, thời hạn bàn giao và mức phạt chậm bàn giao trong hợp đồng.</li></ul>
<div class="tip">Ký đặt cọc ngay tại văn phòng công chứng, hoặc ít nhất tra cứu ngăn chặn xong mới ký, an toàn hơn rất nhiều so với ký tay ở quán cà phê.</div>
</section>

<section class="page">
<span class="kicker">Bước 5 và 6</span>
<h2>Đặt cọc, công chứng, sang tên và nhận nhà</h2>
<h3>Hợp đồng đặt cọc cần có đủ</h3>
{box(["Số tiền cọc và cách thanh toán (nên chuyển khoản, ghi rõ nội dung)", "Giá mua bán và ai chịu thuế, phí nào", "Hạn công chứng hợp đồng mua bán: ngày cụ thể", "Mức phạt nếu một bên không thực hiện (bên bán bội ước thường phạt gấp đôi tiền cọc)", "Danh sách nội thất, thiết bị để lại", "Ngày bàn giao nhà và tình trạng khi bàn giao", "Cách xử lý nếu căn đang thế chấp: thứ tự trả nợ, giải chấp"])}
<p>Với căn đã có sổ, mức cọc do hai bên thỏa thuận, thường 5–10% giá trị. Đừng cọc nhiều khi hồ sơ còn điểm chưa rõ. Hợp đồng mua bán căn hộ giữa cá nhân <b>bắt buộc công chứng</b>.</p>
<h3>Sau công chứng</h3>
<ol><li>Hai bên kê khai, nộp thuế thu nhập cá nhân và lệ phí trước bạ.</li><li>Nộp hồ sơ sang tên tại cơ quan đăng ký đất đai, nhận giấy hẹn.</li><li>Thanh toán phần còn lại theo đúng mốc trong hợp đồng.</li><li>Nhận sổ mới đứng tên bạn.</li></ol>
<h3>Checklist nhận nhà</h3>
{box(["Đối chiếu hiện trạng với lúc xem, chụp ảnh, quay video lưu lại", "Kiểm đủ nội thất, thiết bị theo danh sách trong hợp đồng", "Chốt chỉ số điện, nước; xác nhận phí dịch vụ đã đóng đến tháng nào", "Nhận đủ chìa khóa, thẻ thang máy, thẻ xe; đổi khóa cửa", "Báo ban quản lý cập nhật chủ hộ mới, chuyển tên hợp đồng điện nước, internet"])}
</section>

<section class="page">
<span class="kicker">Rút kinh nghiệm</span>
<h2>8 sai lầm người mua lần đầu hay gặp</h2>
<ol>
<li><b>Xem nhà trước, tính tiền sau.</b> Thích một căn vượt ngân sách rồi vay quá sức.</li>
<li><b>Lấy giá chào làm giá thị trường.</b> Giá trên tin rao thường cao hơn giá chốt, và một căn có thể được nhiều người đăng với giá khác nhau.</li>
<li><b>Chỉ xem một lần, vào ban ngày.</b> Buổi tối mới biết tiếng ồn, ánh đèn, thang máy đông thế nào.</li>
<li><b>Quên chi phí ngoài giá nhà.</b> Thuế phí, sửa sang, nội thất, phí dịch vụ cộng lại không nhỏ.</li>
<li><b>Đặt cọc vội vì sợ mất căn.</b> Chưa xem sổ gốc, chưa tra ngăn chặn, chưa rõ ai ký đã đưa tiền.</li>
<li><b>Thỏa thuận miệng.</b> Nội thất để lại, ngày bàn giao, ai chịu thuế, nếu không ghi trên giấy thì dễ thành tranh cãi.</li>
<li><b>Chỉ nhìn căn, không nhìn tòa.</b> Ban quản lý, chỗ đỗ xe, tình trạng sổ của cả tòa ảnh hưởng tới việc ở lâu dài và bán lại sau này.</li>
<li><b>Mua để cho thuê nhưng không tính lợi suất.</b> Ở Nam Từ Liêm, Cầu Giấy hiện lợi suất cho thuê căn hộ chỉ khoảng 2–3%/năm trên giá mua, nên đừng trông vào tiền thuê để trả lãi vay.</li>
</ol>
<div class="note"><b>Lưu ý:</b> cẩm nang mang tính tham khảo, cập nhật theo quy định và giá thị trường đến tháng {thang}. Với giao dịch cụ thể, hãy xác nhận lại với văn phòng công chứng, ngân hàng và cơ quan thuế.</div>
</section>

<section class="last">
<span class="kicker">Cần người đi cùng?</span>
<h2>Hoàng Lan đồng hành cùng bạn, miễn phí tư vấn</h2>
<p>Mình chuyên căn hộ Nam Từ Liêm, Cầu Giấy, theo sát giá bán, giá thuê từng tháng ở các dự án mình làm. Mình có thể cùng bạn tính ngân sách, lọc căn đúng tầm tiền, đi xem nhà và soát lại giấy tờ trước khi đặt cọc.</p>
<div class="qr"><div><img src="{q_zalo}" alt=""><br>Quét để nhắn Zalo<br>{phone}</div><div><img src="{q_web}" alt=""><br>Bảng giá chung cư<br>cập nhật hằng tháng</div></div>
<p><b>Hoàng Lan</b> · Chứng chỉ hành nghề môi giới bất động sản {SITE.get('chung_chi', 'NA-3512')}<br>Điện thoại/Zalo: {phone} · Website: {SITE['ten_mien']}</p>
</section>
</body></html>"""

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    src = os.path.join(tmp, "cam-nang.html")
    open(src, "w").write(html)
    subprocess.run(["google-chrome", "--headless", "--no-sandbox", "--no-pdf-header-footer",
                    f"--print-to-pdf={OUT}", "file://" + src], check=True, capture_output=True)
print("Đã tạo", OUT, os.path.getsize(OUT) // 1024, "KB")
