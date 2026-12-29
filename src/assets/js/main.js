(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const fmt = n => Math.round(n).toLocaleString('vi-VN');
  const money = n => fmt(n) + ' đ';

  // Menu mobile
  const mb = $('.menu-btn'), menu = $('.menu');
  if (mb) mb.addEventListener('click', () => { const o = menu.classList.toggle('open'); mb.setAttribute('aria-expanded', o); });

  // Chép link (bản tin)
  $$('.copy-link').forEach(b => b.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(b.dataset.url); b.textContent = 'Đã chép link!'; } catch (e) { prompt('Chép link này:', b.dataset.url); }
  }));

  // Lọc bài theo chuyên mục
  $$('.chips').forEach(box => {
    const grid = box.parentElement.querySelector('.filterable');
    if (!grid) return;
    box.addEventListener('click', ev => {
      const b = ev.target.closest('.chip'); if (!b) return;
      $$('.chip', box).forEach(x => x.classList.toggle('active', x === b));
      const f = b.dataset.filter;
      $$('.card', grid).forEach(c => c.classList.toggle('hide', f !== 'all' && c.dataset.cat !== f));
    });
  });

  // Nút hỏi căn: chép sẵn lời nhắn rồi mở Zalo
  $$('a.can-hoi').forEach(a => a.addEventListener('click', () => {
    if (navigator.clipboard) navigator.clipboard.writeText(a.dataset.msg).catch(() => {});
  }));

  // Xem ảnh lớn
  $$('a.lb').forEach(a => a.addEventListener('click', ev => {
    ev.preventDefault();
    const d = document.createElement('div'); d.className = 'lightbox';
    d.innerHTML = '<img alt="" src="' + a.getAttribute('href') + '">';
    d.addEventListener('click', () => d.remove());
    document.body.appendChild(d);
  }));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { const l = $('.lightbox'); if (l) l.remove(); } });

  // Form tư vấn
  $$('#lead-form').forEach(form => form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const msg = $('.form-msg', form);
    const data = Object.fromEntries(new FormData(form).entries());
    if (!data.ho_ten.trim() || data.dien_thoai.replace(/\D/g, '').length < 9) {
      msg.className = 'form-msg err'; msg.textContent = 'Bạn vui lòng nhập họ tên và số điện thoại hợp lệ.'; return;
    }
    data.trang = location.pathname;
    const ep = (window.SITE || {}).form_endpoint;
    if (ep) {
      try {
        const r = await fetch(ep, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) });
        if (!r.ok) throw 0;
        form.reset(); msg.className = 'form-msg ok'; msg.textContent = 'Cảm ơn bạn! Hoàng Lan sẽ gọi lại trong ngày làm việc.'; return;
      } catch (e) { /* chuyển sang Zalo */ }
    }
    const text = `Chào Hoàng Lan, mình là ${data.ho_ten} (${data.dien_thoai}). Nhu cầu: ${data.nhu_cau}. Khu vực: ${data.khu_vuc}. Ngân sách: ${data.ngan_sach}. ${data.ghi_chu || ''}`;
    try { await navigator.clipboard.writeText(text); } catch (e) {}
    msg.className = 'form-msg ok';
    msg.innerHTML = 'Đã chép sẵn lời nhắn của bạn. <a href="https://zalo.me/' + window.SITE.zalo + '" target="_blank" rel="noopener"><b>Bấm vào đây để mở Zalo</b></a> và dán gửi cho Hoàng Lan nhé!';
  }));

  // Form ký gửi (gửi qua form_endpoint nếu có, không thì chép lời nhắn và mở Zalo)
  $$('form.zalo-form').forEach(form => form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const msg = $('.form-msg', form);
    const data = Object.fromEntries(new FormData(form).entries());
    if (!(data['Họ tên'] || '').trim() || (data['Điện thoại'] || '').replace(/\D/g, '').length < 9) {
      msg.className = 'form-msg err'; msg.textContent = 'Bạn vui lòng nhập họ tên và số điện thoại hợp lệ.'; return;
    }
    data.trang = location.pathname;
    const taiFile = () => {
      const f = form.dataset.download; if (!f) return;
      const a = document.createElement('a'); a.href = f; a.download = ''; document.body.appendChild(a); a.click(); a.remove();
      msg.insertAdjacentHTML('beforeend', '<br><a class="btn" style="margin-top:10px" href="' + f + '" download>Tải cẩm nang (PDF)</a>');
    };
    const ep = (window.SITE || {}).form_endpoint;
    if (ep) {
      try {
        const r = await fetch(ep, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(data) });
        if (!r.ok) throw 0;
        form.reset(); msg.className = 'form-msg ok'; msg.textContent = 'Cảm ơn bạn! Hoàng Lan sẽ gọi lại trong ngày làm việc.'; taiFile(); return;
      } catch (e) { /* chuyển sang Zalo */ }
    }
    const text = 'Chào Hoàng Lan, ' + (form.dataset.title || '') + ': ' + Object.entries(data).filter(([k, v]) => v && k !== 'trang').map(([k, v]) => k + ': ' + v).join('. ');
    try { await navigator.clipboard.writeText(text); } catch (e) {}
    msg.className = 'form-msg ok';
    if (form.dataset.download) {
      msg.className = 'form-msg ok';
      msg.innerHTML = 'Cảm ơn bạn! Cẩm nang đang được tải về. Muốn được tư vấn thêm, <a href="https://zalo.me/' + window.SITE.zalo + '" target="_blank" rel="noopener"><b>nhắn Zalo cho Hoàng Lan</b></a> (lời nhắn đã được chép sẵn, bạn chỉ cần dán).';
      taiFile(); return;
    }
    msg.innerHTML = 'Đã chép sẵn lời nhắn của bạn. <a href="https://zalo.me/' + window.SITE.zalo + '" target="_blank" rel="noopener"><b>Bấm vào đây để mở Zalo</b></a> và dán gửi cho Hoàng Lan nhé!';
  }));

  // ---------- Tính lãi vay
  const loan = $('#calc-loan');
  if (loan) {
    const f = $('form', loan), out = $('.calc-out', loan);
    const run = () => {
      const v = +f.vay.value * 1e6, n = Math.max(1, Math.round(+f.nam.value * 12));
      const ud = Math.min(n, +f.thang_ud.value || 0), r1 = +f.ls1.value / 1200, r2 = +f.ls2.value / 1200, kieu = f.kieu.value;
      let du = v, rows = '', tongLai = 0, dau = 0, max = 0;
      for (let k = 1; k <= n; k++) {
        const r = k <= ud ? r1 : r2, lai = du * r, con = n - k + 1;
        let goc;
        if (kieu === 'giam') goc = v / n;
        else goc = (r === 0 ? du / con : du * r / (1 - Math.pow(1 + r, -con))) - lai;
        const tra = goc + lai; du = Math.max(0, du - goc); tongLai += lai;
        if (k === 1) dau = tra; if (k === ud + 1 || (ud === 0 && k === 1)) max = tra;
        if (k <= 24 || k % 12 === 0 || k === n) rows += `<tr><td>Tháng ${k}</td><td>${fmt(goc)}</td><td>${fmt(lai)}</td><td><b>${fmt(tra)}</b></td><td>${fmt(du)}</td></tr>`;
      }
      out.querySelector('.kpis').innerHTML =
        `<div class="kpi hl"><span>Trả tháng đầu</span><b>${money(dau)}</b></div>` +
        `<div class="kpi"><span>Trả khi hết ưu đãi</span><b>${money(max || dau)}</b></div>` +
        `<div class="kpi"><span>Tổng tiền lãi</span><b>${money(tongLai)}</b></div>` +
        `<div class="kpi"><span>Thu nhập tối thiểu nên có*</span><b>${money((max || dau) / 0.4)}</b></div>`;
      out.querySelector('.sched').innerHTML = '<thead><tr><th>Kỳ</th><th>Gốc</th><th>Lãi</th><th>Phải trả</th><th>Dư nợ còn</th></tr></thead><tbody>' + rows + '</tbody>';
    };
    f.addEventListener('input', run); run();
    out.insertAdjacentHTML('beforeend', '<p class="note">* Theo quy tắc tiền trả nợ không quá 40% thu nhập. Bảng hiển thị 24 tháng đầu và các mốc cuối năm. Kết quả chỉ để tham khảo, lãi suất thực tế theo từng ngân hàng.</p>');
  }

  // ---------- Thuế phí sang tên
  const tax = $('#calc-tax');
  if (tax) {
    const f = $('form', tax), out = $('.calc-out', tax);
    const cc = v => { // phí công chứng – Thông tư 257/2016/TT-BTC
      const T = 1e9, M = 1e6; let p;
      if (v < 50 * M) p = 50000; else if (v <= 100 * M) p = 100000; else if (v <= T) p = v * 0.001;
      else if (v <= 3 * T) p = M + (v - T) * 0.0006; else if (v <= 5 * T) p = 2.2 * M + (v - 3 * T) * 0.0005;
      else if (v <= 10 * T) p = 3.2 * M + (v - 5 * T) * 0.0004; else if (v <= 100 * T) p = 5.2 * M + (v - 10 * T) * 0.0003;
      else p = 32.2 * M + (v - 100 * T) * 0.0002;
      return Math.min(p, 70 * M);
    };
    const run = () => {
      const v = +f.gia.value * 1e6, tncn = f.mien.checked ? 0 : v * 0.02, tb = v * 0.005, c = cc(v), t = tncn + tb + c;
      out.querySelector('.kpis').innerHTML = `<div class="kpi hl"><span>Tổng thuế phí ước tính</span><b>${money(t)}</b></div><div class="kpi"><span>Tỷ lệ trên giá trị</span><b>${(t / v * 100).toFixed(2)}%</b></div>`;
      out.querySelector('.sched').innerHTML = `<thead><tr><th>Khoản</th><th>Thường do</th><th>Số tiền</th></tr></thead><tbody>
        <tr><td>Thuế thu nhập cá nhân (2%)</td><td>Bên bán</td><td>${money(tncn)}</td></tr>
        <tr><td>Lệ phí trước bạ (0,5%)</td><td>Bên mua</td><td>${money(tb)}</td></tr>
        <tr><td>Phí công chứng hợp đồng</td><td>Thỏa thuận</td><td>${money(c)}</td></tr>
        <tr><td><b>Tổng cộng</b></td><td></td><td><b>${money(t)}</b></td></tr></tbody>`;
    };
    f.addEventListener('input', run); run();
  }

  // ---------- Hướng nhà theo tuổi (Bát trạch)
  const hg = $('#calc-huong');
  if (hg) {
    const f = $('form', hg), out = $('.calc-out', hg);
    const Q = {1:['Khảm','Thủy','Đông'],2:['Khôn','Thổ','Tây'],3:['Chấn','Mộc','Đông'],4:['Tốn','Mộc','Đông'],6:['Càn','Kim','Tây'],7:['Đoài','Kim','Tây'],8:['Cấn','Thổ','Tây'],9:['Ly','Hỏa','Đông']};
    // [Sinh khí, Thiên y, Diên niên, Phục vị, Họa hại, Ngũ quỷ, Lục sát, Tuyệt mệnh]
    const H = {1:['Đông Nam','Đông','Nam','Bắc','Tây','Đông Bắc','Tây Bắc','Tây Nam'],2:['Đông Bắc','Tây','Tây Bắc','Tây Nam','Đông','Đông Nam','Nam','Bắc'],
      3:['Nam','Bắc','Đông Nam','Đông','Tây Nam','Tây Bắc','Đông Bắc','Tây'],4:['Bắc','Nam','Đông','Đông Nam','Tây Bắc','Tây Nam','Tây','Đông Bắc'],
      6:['Tây','Đông Bắc','Tây Nam','Tây Bắc','Đông Nam','Đông','Bắc','Nam'],7:['Tây Bắc','Tây Nam','Đông Bắc','Tây','Bắc','Nam','Đông Nam','Đông'],
      8:['Tây Nam','Tây Bắc','Tây','Đông Bắc','Nam','Bắc','Đông','Đông Nam'],9:['Đông','Đông Nam','Bắc','Nam','Đông Bắc','Tây','Tây Nam','Tây Bắc']};
    const G = [['Sinh khí','tài lộc, danh tiếng'],['Thiên y','sức khỏe, quý nhân'],['Diên niên','hòa thuận, bền vững'],['Phục vị','bình yên, vững vàng']];
    const B = [['Họa hại','thị phi, trắc trở'],['Ngũ quỷ','hao tài, tranh cãi'],['Lục sát','bất hòa, kiện tụng'],['Tuyệt mệnh','nặng nhất, nên tránh']];
    const red = x => { while (x > 9) x = String(x).split('').reduce((a, b) => a + +b, 0); return x; };
    const run = () => {
      const y = +f.nam.value, nam = f.gt.value === 'nam';
      if (y < 1900 || y > 2099) { out.innerHTML = ''; return; }
      const s = red(y % 100); let k;
      if (y < 2000) k = nam ? 10 - s : red(5 + s); else k = nam ? 9 - s : red(6 + s);
      if (k === 0) k = 9; if (k === 10) k = 1;
      if (k === 5) k = nam ? 2 : 8;
      const q = Q[k], h = H[k];
      out.innerHTML = `<div class="kpis"><div class="kpi hl"><span>Cung mệnh</span><b>${q[0]} (${q[1]})</b></div><div class="kpi"><span>Nhóm</span><b>${q[2]} tứ mệnh</b></div></div>
        <div class="dirs"><div class="dir-box good"><h3>4 hướng tốt</h3><ul>${G.map((g, i) => `<li><b>${h[i]}</b> – ${g[0]}: ${g[1]}</li>`).join('')}</ul></div>
        <div class="dir-box bad"><h3>4 hướng nên tránh</h3><ul>${B.map((g, i) => `<li><b>${h[i + 4]}</b> – ${g[0]}: ${g[1]}</li>`).join('')}</ul></div></div>
        <p class="note">Với căn hộ chung cư, thường xét theo hướng cửa chính căn hộ. Thông tin theo trường phái Bát trạch, mang tính tham khảo văn hóa — hãy ưu tiên ánh sáng, gió và công năng thực tế.</p>`;
    };
    f.addEventListener('input', run); run();
  }
})();
