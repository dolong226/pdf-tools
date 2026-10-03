const PAGES_HINT = 'Ví dụ: 1-3, 5, 8- (8- nghĩa là từ trang 8 đến hết)';
const IMAGE_TYPES = '.png,.jpg,.jpeg,.webp,.bmp,.gif,.tif,.tiff';

const OCR_LANG = {
  key: 'lang', label: 'Ngôn ngữ trong tài liệu', type: 'select', options: [
    ['vie+eng', 'Tiếng Việt + tiếng Anh'],
    ['vie', 'Chỉ tiếng Việt'],
    ['eng', 'Chỉ tiếng Anh'],
  ],
};
const OCR_HINT = 'Lần đầu dùng cần có mạng để tải dữ liệu nhận dạng (khoảng 5 MB). Mỗi trang mất chừng vài giây.';

const TOOLS = [
  { group: 'Sắp xếp' },
  {
    id: 'merge', name: 'Gộp PDF', action: 'Gộp file', accept: '.pdf', multiple: true, min: 2,
    desc: 'Nối nhiều file PDF thành một, theo thứ tự trong danh sách.',
  },
  {
    id: 'organize', name: 'Sắp xếp trang', action: 'Lưu file mới', accept: '.pdf', single: true, organize: true,
    desc: 'Xem toàn bộ trang rồi kéo thả để đổi thứ tự, xoay hoặc bỏ từng trang.',
  },
  {
    id: 'split', name: 'Tách / trích trang', action: 'Tách', accept: '.pdf',
    desc: 'Lấy ra một số trang, hoặc chia file thành nhiều file nhỏ.',
    fields: [
      {
        key: 'mode', label: 'Cách tách', type: 'select', options: [
          ['ranges', 'Lấy các trang tôi chọn'],
          ['each', 'Mỗi trang một file'],
          ['every', 'Cứ N trang một file'],
        ],
      },
      {
        key: 'pages', label: 'Trang cần lấy', type: 'text', placeholder: '1-3, 5, 8-',
        hint: PAGES_HINT + '. Dùng dấu ; để tách thành nhiều file, ví dụ: 1-5; 6-10',
        showIf: (o) => o.mode === 'ranges',
      },
      { key: 'every', label: 'Số trang mỗi file', type: 'number', value: 2, min: 1, showIf: (o) => o.mode === 'every' },
    ],
  },
  {
    id: 'delete', name: 'Xoá trang', action: 'Xoá trang', accept: '.pdf',
    desc: 'Bỏ các trang không cần khỏi file.',
    fields: [{ key: 'pages', label: 'Trang cần xoá', type: 'text', placeholder: '2, 4-6', hint: PAGES_HINT }],
  },
  {
    id: 'rotate', name: 'Xoay trang', action: 'Xoay', accept: '.pdf',
    desc: 'Xoay các trang bị ngược hoặc nằm ngang.',
    fields: [
      {
        key: 'angle', label: 'Góc xoay', type: 'select', options: [
          ['90', '90° theo chiều kim đồng hồ'],
          ['180', '180°'],
          ['270', '90° ngược chiều kim đồng hồ'],
        ],
      },
      { key: 'pages', label: 'Trang cần xoay', type: 'text', placeholder: 'Để trống = tất cả', hint: PAGES_HINT },
    ],
  },
  {
    id: 'compress', name: 'Nén PDF', action: 'Nén', accept: '.pdf',
    desc: 'Giảm dung lượng file, hiệu quả nhất với PDF nhiều ảnh.',
    fields: [
      {
        key: 'level', label: 'Mức nén', type: 'select', value: 'medium', options: [
          ['light', 'Nhẹ: giữ nguyên chất lượng ảnh'],
          ['medium', 'Vừa: ảnh 150 dpi'],
          ['strong', 'Mạnh: ảnh 96 dpi, mờ hơn'],
        ],
      },
    ],
  },

  { group: 'Chuyển đổi' },
  {
    id: 'to-images', name: 'PDF → Ảnh', action: 'Chuyển thành ảnh', accept: '.pdf',
    desc: 'Xuất mỗi trang thành một ảnh. Nhiều trang sẽ được đóng gói vào file zip.',
    fields: [
      { key: 'fmt', label: 'Định dạng', type: 'select', options: [['png', 'PNG (nét, nặng hơn)'], ['jpg', 'JPG (nhẹ hơn)']] },
      {
        key: 'dpi', label: 'Độ phân giải', type: 'select', value: '150', options: [
          ['96', '96 dpi: xem trên màn hình'],
          ['150', '150 dpi: cân bằng'],
          ['300', '300 dpi: in ấn'],
        ],
      },
      { key: 'pages', label: 'Trang', type: 'text', placeholder: 'Để trống = tất cả', hint: PAGES_HINT },
    ],
  },
  {
    id: 'from-images', name: 'Ảnh → PDF', action: 'Tạo PDF', accept: IMAGE_TYPES, multiple: true,
    desc: 'Ghép nhiều ảnh thành một file PDF, mỗi ảnh một trang.',
    fields: [
      { key: 'size', label: 'Khổ trang', type: 'select', options: [['a4', 'A4, ảnh co vừa trang'], ['original', 'Theo kích thước ảnh']] },
      { key: 'margin', label: 'Lề (point)', type: 'number', value: 0, min: 0, max: 200 },
    ],
  },
  {
    id: 'to-docx', name: 'PDF → Word', action: 'Chuyển sang Word', accept: '.pdf',
    desc: 'Chuyển PDF thành file .docx sửa được. Bố cục phức tạp có thể bị lệch.',
    fields: [
      { key: 'ocr', label: 'File scan: nhận dạng chữ (OCR)', type: 'checkbox', hint: 'Với file scan, kết quả chỉ có phần chữ, không giữ bố cục.' },
      { ...OCR_LANG, showIf: (o) => o.ocr },
    ],
  },
  {
    id: 'from-office', name: 'Office → PDF', action: 'Chuyển sang PDF',
    accept: '.docx,.doc,.rtf,.odt,.pptx,.ppt,.ppsx,.xlsx,.xls',
    desc: 'Xuất file Word, PowerPoint hoặc Excel thành PDF. Cần máy có Microsoft Office hoặc LibreOffice.',
  },
  {
    id: 'to-text', name: 'PDF → Văn bản', action: 'Lấy văn bản', accept: '.pdf',
    desc: 'Lấy toàn bộ chữ trong PDF ra file .txt.',
    fields: [
      { key: 'ocr', label: 'File scan: nhận dạng chữ (OCR)', type: 'checkbox', hint: OCR_HINT },
      { ...OCR_LANG, showIf: (o) => o.ocr },
    ],
  },
  {
    id: 'ocr', name: 'OCR file scan', action: 'Nhận dạng chữ', accept: '.pdf',
    desc: 'Thêm lớp chữ ẩn vào PDF scan để tìm kiếm và bôi chọn, sao chép được. Hình trang giữ nguyên.',
    fields: [
      { ...OCR_LANG, hint: OCR_HINT },
      {
        key: 'quality', label: 'Độ kỹ', type: 'select', options: [
          ['standard', 'Thường: nhanh, đủ cho chữ in rõ'],
          ['high', 'Kỹ: chậm hơn, hợp với chữ nhỏ hoặc mờ'],
        ],
      },
    ],
  },

  { group: 'Chèn thêm' },
  {
    id: 'page-numbers', name: 'Đánh số trang', action: 'Đánh số', accept: '.pdf',
    desc: 'In số trang lên đầu hoặc cuối mỗi trang.',
    fields: [
      {
        key: 'position', label: 'Vị trí', type: 'select', value: 'bottom-center', options: [
          ['bottom-center', 'Cuối trang, ở giữa'],
          ['bottom-right', 'Cuối trang, bên phải'],
          ['bottom-left', 'Cuối trang, bên trái'],
          ['top-center', 'Đầu trang, ở giữa'],
          ['top-right', 'Đầu trang, bên phải'],
          ['top-left', 'Đầu trang, bên trái'],
        ],
      },
      {
        key: 'fmt', label: 'Kiểu', type: 'select', options: [
          ['n', '1'],
          ['n-total', '1 / 12'],
          ['page', 'Trang 1'],
          ['page-total', 'Trang 1 / 12'],
        ],
      },
      { key: 'start', label: 'Bắt đầu từ số', type: 'number', value: 1 },
      { key: 'size', label: 'Cỡ chữ', type: 'number', value: 11, min: 6, max: 48 },
      { key: 'pages', label: 'Trang cần đánh số', type: 'text', placeholder: 'Để trống = tất cả', hint: 'Ví dụ: 2- để bỏ qua trang bìa' },
    ],
  },
  {
    id: 'watermark', name: 'Watermark', action: 'Chèn watermark', accept: '.pdf',
    desc: 'In chữ mờ đè lên giữa trang, ví dụ "Bản nháp" hoặc tên bạn.',
    fields: [
      { key: 'text', label: 'Nội dung', type: 'text', placeholder: 'BẢN NHÁP' },
      { key: 'angle', label: 'Hướng chữ', type: 'select', options: [['45', 'Chéo'], ['0', 'Ngang']] },
      {
        key: 'opacity', label: 'Độ đậm', type: 'select', value: '20', options: [
          ['10', 'Rất mờ'],
          ['20', 'Mờ'],
          ['35', 'Vừa'],
          ['60', 'Đậm'],
        ],
      },
      { key: 'color', label: 'Màu', type: 'select', options: [['gray', 'Xám'], ['red', 'Đỏ'], ['blue', 'Xanh'], ['black', 'Đen']] },
      { key: 'pages', label: 'Trang', type: 'text', placeholder: 'Để trống = tất cả', hint: PAGES_HINT },
    ],
  },
  {
    id: 'stamp-image', name: 'Chèn ảnh / chữ ký', action: 'Chèn ảnh', accept: '.pdf',
    desc: 'Dán một ảnh lên trang, ví dụ chữ ký hoặc con dấu. Ảnh PNG nền trong suốt cho kết quả đẹp nhất.',
    fields: [
      { key: 'image', label: 'Ảnh cần chèn', type: 'file', accept: IMAGE_TYPES },
      {
        key: 'position', label: 'Vị trí', type: 'select', value: 'bottom-right', options: [
          ['bottom-right', 'Cuối trang, bên phải'],
          ['bottom-center', 'Cuối trang, ở giữa'],
          ['bottom-left', 'Cuối trang, bên trái'],
          ['middle-center', 'Chính giữa trang'],
          ['top-right', 'Đầu trang, bên phải'],
          ['top-center', 'Đầu trang, ở giữa'],
          ['top-left', 'Đầu trang, bên trái'],
        ],
      },
      { key: 'width', label: 'Chiều rộng ảnh (% bề ngang trang)', type: 'number', value: 25, min: 5, max: 100 },
      { key: 'pages', label: 'Trang', type: 'text', placeholder: 'Để trống = trang cuối', hint: PAGES_HINT },
    ],
  },

  { group: 'Bảo mật' },
  {
    id: 'lock', name: 'Đặt mật khẩu', action: 'Đặt mật khẩu', accept: '.pdf',
    desc: 'Mã hoá file, phải nhập mật khẩu mới mở được.',
    fields: [{ key: 'password', label: 'Mật khẩu', type: 'password' }],
  },
  {
    id: 'unlock', name: 'Gỡ mật khẩu', action: 'Gỡ mật khẩu', accept: '.pdf',
    desc: 'Tạo bản không còn mật khẩu. Bạn cần biết mật khẩu hiện tại.',
    fields: [{ key: 'password', label: 'Mật khẩu hiện tại', type: 'password', hint: 'Để trống nếu file chỉ bị khoá chỉnh sửa/in.' }],
  },
];

const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
};

let tool = null;
// công cụ ghép (multiple) cần nhiều file theo thứ tự; công cụ còn lại nhận nhiều file để xử lý hàng loạt
const acceptsMany = () => tool.multiple || !tool.single;
let files = []; // [{ file, meta }]
let busy = false;
// ảnh thu nhỏ các trang của file PDF duy nhất đang chọn: { file, thumbs, layout }; thumbs là null khi đang tải.
// layout là thứ tự trang trong công cụ sắp xếp: [{ page: số trang gốc, rotate: góc xoay thêm }]
let preview = null;
let dragIndex = null;
let lastUrl = null;

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
}

function setStatus(text = '', kind = '') {
  const status = $('status');
  status.className = `status ${kind}`;
  status.replaceChildren(text);
}

function matchesAccept(file) {
  const name = file.name.toLowerCase();
  return tool.accept.split(',').some((ext) => name.endsWith(ext));
}

async function loadInfo(entry) {
  if (!entry.file.name.toLowerCase().endsWith('.pdf')) return;
  const body = new FormData();
  body.append('file', entry.file);
  try {
    const res = await fetch('/api/info', { method: 'POST', body });
    if (!res.ok) throw new Error();
    const info = await res.json();
    entry.meta = info.encrypted ? 'có mật khẩu' : `${info.pages} trang`;
  } catch {
    entry.meta = 'không đọc được';
  }
  renderFiles();
}

function addFiles(list) {
  const picked = [...list];
  const valid = picked.filter(matchesAccept);
  if (valid.length < picked.length) {
    setStatus(`Công cụ này chỉ nhận file ${tool.accept.replaceAll(',', ', ')}`, 'err');
  } else {
    setStatus();
  }
  if (!valid.length) return;
  const entries = valid.map((file) => ({ file, meta: '' }));
  files = acceptsMany() ? [...files, ...entries] : [entries[0]];
  renderFiles();
  (acceptsMany() ? entries : [entries[0]]).forEach(loadInfo);
}

const pagesInput = () => $('fields').elements.pages;

// Đọc chuỗi kiểu "1-3, 5, 8-" thành tập số trang; phần gõ dở hoặc sai thì bỏ qua
function parsePageText(text, total) {
  const picked = new Set();
  for (const part of text.split(/[,;]/)) {
    const match = /^\s*(\d*)\s*(-?)\s*(\d*)\s*$/.exec(part);
    if (!match || (!match[1] && !match[3])) continue;
    const start = match[1] ? Number(match[1]) : 1;
    const end = match[2] ? (match[3] ? Number(match[3]) : total) : start;
    for (let page = Math.max(1, Math.min(start, end)); page <= Math.min(total, Math.max(start, end)); page++) {
      picked.add(page);
    }
  }
  return picked;
}

function formatPageText(picked) {
  const sorted = [...picked].sort((a, b) => a - b);
  const parts = [];
  for (let i = 0; i < sorted.length; i++) {
    let j = i;
    while (sorted[j + 1] === sorted[j] + 1) j++;
    parts.push(i === j ? `${sorted[i]}` : `${sorted[i]}-${sorted[j]}`);
    i = j;
  }
  return parts.join(', ');
}

async function loadPreview() {
  const wanted = tool.organize || pagesInput();
  const file = wanted && files.length === 1 ? files[0].file : null;
  if ((preview && preview.file) === file) return;
  preview = file && { file, thumbs: null, layout: [] };
  renderPages();
  if (!file) return;
  const body = new FormData();
  body.append('file', file);
  let thumbs = null;
  try {
    const res = await fetch('/api/preview', { method: 'POST', body });
    if (res.ok) thumbs = (await res.json()).pages;
  } catch { /* không có ảnh xem trước thì vẫn gõ số trang được */ }
  if (files.length !== 1 || files[0].file !== file) return; // đã đổi file trong lúc chờ
  if (thumbs) {
    preview = { file, thumbs, layout: thumbs.map((_, i) => ({ page: i + 1, rotate: 0 })) };
  } else {
    preview.failed = true; // ví dụ file có mật khẩu; ghi nhớ để không tải lại mãi
  }
  renderPages();
}

function pageCell(src, page, picked) {
  const cell = el('li', { className: picked.has(page) ? 'on' : '', title: `Trang ${page}` },
    el('div', { className: 'thumb' }, el('img', { src, alt: '', draggable: false })),
    el('span', { className: 'num', textContent: page }),
  );
  cell.onclick = () => {
    if (!picked.delete(page)) picked.add(page);
    pagesInput().value = formatPageText(picked);
    renderPages();
  };
  return cell;
}

function moveLayout(from, to) {
  const [moved] = preview.layout.splice(from, 1);
  preview.layout.splice(to, 0, moved);
  renderPages();
}

function organizeCell(item, index) {
  const img = el('img', { src: preview.thumbs[item.page - 1], alt: '', draggable: false });
  img.style.transform = `rotate(${item.rotate}deg)`;
  const button = (textContent, title, onclick, disabled = false) => el('button', { type: 'button', textContent, title, onclick, disabled });
  const cell = el('li', { draggable: true, title: `Trang ${item.page} của file gốc` },
    el('div', { className: 'thumb' }, img),
    el('span', { className: 'num', textContent: item.page }),
    el('div', { className: 'cell-tools' },
      button('←', 'Đưa lên trước', () => moveLayout(index, index - 1), index === 0),
      button('↻', 'Xoay 90°', () => { item.rotate = (item.rotate + 90) % 360; renderPages(); }),
      button('✕', 'Bỏ trang này', () => { preview.layout.splice(index, 1); renderPages(); }),
      button('→', 'Đưa ra sau', () => moveLayout(index, index + 1), index === preview.layout.length - 1),
    ),
  );
  cell.ondragstart = (e) => {
    dragIndex = index;
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/plain', String(index));
  };
  cell.ondragover = (e) => {
    if (dragIndex === null) return;
    e.preventDefault();
    cell.classList.add('target');
  };
  cell.ondragleave = () => cell.classList.remove('target');
  cell.ondrop = (e) => {
    e.preventDefault();
    if (dragIndex !== null) moveLayout(dragIndex, index);
  };
  cell.ondragend = () => { dragIndex = null; };
  return cell;
}

function renderOrganizer() {
  const { thumbs, layout } = preview;
  const changed = layout.length !== thumbs.length || layout.some((item, i) => item.page !== i + 1 || item.rotate);
  const hint = $('pages-hint');
  hint.replaceChildren('Kéo trang để đổi thứ tự, hoặc dùng các nút dưới mỗi trang. ');
  if (changed) {
    hint.append(el('button', {
      type: 'button', className: 'link', textContent: 'Khôi phục ban đầu',
      onclick: () => { preview.layout = thumbs.map((_, i) => ({ page: i + 1, rotate: 0 })); renderPages(); },
    }));
  }
  $('pages').className = 'pages organizer';
  $('pages').replaceChildren(...layout.map(organizeCell));
  updateRun();
}

function renderPages() {
  const list = $('pages');
  const hint = $('pages-hint');
  const input = pagesInput();
  const visible = preview && (tool.organize || (input && !$('field-pages').hidden));
  hint.hidden = !visible;
  list.hidden = !visible || !preview.thumbs;
  if (!visible) return;
  if (!preview.thumbs) {
    hint.textContent = preview.failed ? 'Không tạo được ảnh xem trước của file này.' : 'Đang tạo ảnh xem trước…';
    return;
  }
  if (tool.organize) {
    renderOrganizer();
    return;
  }
  list.className = 'pages';
  hint.textContent = 'Bấm vào trang để chọn hoặc bỏ chọn, hoặc gõ số trang ở ô bên dưới.';
  const picked = parsePageText(input.value, preview.thumbs.length);
  list.replaceChildren(...preview.thumbs.map((src, i) => pageCell(src, i + 1, picked)));
}

function move(index, delta) {
  const target = index + delta;
  [files[index], files[target]] = [files[target], files[index]];
  renderFiles();
}

function renderFiles() {
  $('files').replaceChildren(...files.map((entry, i) => {
    const row = el('li', {},
      el('span', { className: 'name', textContent: entry.file.name, title: entry.file.name }),
      el('span', { className: 'meta', textContent: [entry.meta, formatSize(entry.file.size)].filter(Boolean).join(' · ') }),
    );
    if (tool.multiple) {
      row.append(
        el('button', { type: 'button', textContent: '↑', title: 'Đưa lên', disabled: i === 0, onclick: () => move(i, -1) }),
        el('button', { type: 'button', textContent: '↓', title: 'Đưa xuống', disabled: i === files.length - 1, onclick: () => move(i, 1) }),
      );
    }
    row.append(el('button', {
      type: 'button', textContent: '✕', title: 'Bỏ file này',
      onclick: () => { files.splice(i, 1); renderFiles(); },
    }));
    return row;
  }));
  updateRun();
  loadPreview();
}

function updateRun() {
  const ready = !tool.organize || (preview && preview.layout.length > 0);
  $('run').disabled = busy || files.length < (tool.min || 1) || !ready;
}

function readOptions() {
  const options = {};
  for (const input of $('fields').elements) {
    if (!input.name || input.type === 'file') continue;
    options[input.name] = input.type === 'checkbox' ? input.checked : input.value;
  }
  return options;
}

function updateVisibility() {
  const options = readOptions();
  for (const field of tool.fields || []) {
    if (field.showIf) $(`field-${field.key}`).hidden = !field.showIf(options);
  }
  renderPages();
}

function renderFields() {
  $('fields').replaceChildren(...(tool.fields || []).map((field) => {
    let input;
    if (field.type === 'select') {
      input = el('select', {}, ...field.options.map(([value, text]) => el('option', { value, textContent: text })));
    } else {
      input = el('input', { type: field.type, placeholder: field.placeholder || '' });
      if (field.min !== undefined) input.min = field.min;
      if (field.max !== undefined) input.max = field.max;
      if (field.type === 'password') input.autocomplete = 'off';
      if (field.type === 'file') input.accept = field.accept;
    }
    input.name = field.key;
    if (field.value !== undefined) input.value = field.value;
    input.addEventListener('input', updateVisibility);
    const label = field.type === 'checkbox'
      ? el('label', { id: `field-${field.key}`, className: 'check' }, input, field.label)
      : el('label', { id: `field-${field.key}` }, field.label, input);
    if (field.hint) label.append(el('span', { className: 'hint', textContent: field.hint }));
    return label;
  }));
  updateVisibility();
}

function selectTool(id) {
  tool = TOOLS.find((t) => t.id === id);
  files = [];
  preview = null;
  for (const button of $('nav').querySelectorAll('button')) {
    button.classList.toggle('active', button.dataset.id === id);
  }
  $('title').textContent = tool.name;
  $('desc').textContent = tool.desc;
  const many = tool.multiple ? ' · chọn được nhiều file' : ' · nhiều file sẽ được xử lý hàng loạt';
  $('accept').textContent = tool.accept.replaceAll(',', ', ') + (acceptsMany() ? many : '');
  $('picker').accept = tool.accept;
  $('picker').multiple = acceptsMany();
  $('run').textContent = tool.action;
  renderFields();
  renderFiles();
  setStatus();
  history.replaceState(null, '', `#${id}`);
}

function download(blob, name) {
  if (lastUrl) URL.revokeObjectURL(lastUrl);
  lastUrl = URL.createObjectURL(blob);
  const link = el('a', { href: lastUrl, download: name, textContent: name });
  link.click();
  return link;
}

async function run() {
  // các ô đang ẩn không thuộc chế độ đang chọn nên không gửi đi
  const options = readOptions();
  for (const field of tool.fields || []) {
    if (field.showIf && !field.showIf(options)) delete options[field.key];
  }
  if (tool.organize) options.pages = preview.layout;
  const body = new FormData();
  for (const entry of files) body.append('files', entry.file);
  body.append('options', JSON.stringify(options));
  // ô chọn file trong phần tuỳ chọn (ví dụ ảnh chữ ký) gửi kèm dưới tên "extra"
  const extra = $('fields').querySelector('input[type=file]');
  if (extra) {
    if (!extra.files.length) {
      setStatus('Chưa chọn ảnh để chèn.', 'err');
      return;
    }
    body.append('extra', extra.files[0]);
  }

  busy = true;
  updateRun();
  setStatus('Đang xử lý…');
  try {
    const res = await fetch(`/api/${tool.id}`, { method: 'POST', body });
    if (!res.ok) {
      const error = await res.json().catch(() => ({}));
      throw new Error(typeof error.detail === 'string' ? error.detail : 'Có lỗi xảy ra.');
    }
    const match = /filename\*=UTF-8''(.+)$/.exec(res.headers.get('Content-Disposition') || '');
    const name = match ? decodeURIComponent(match[1]) : 'ket-qua';
    const blob = await res.blob();
    const link = download(blob, name);
    const status = $('status');
    status.className = 'status ok';
    status.replaceChildren('Xong: ', link, ` (${formatSize(blob.size)})`);
  } catch (error) {
    const offline = error instanceof TypeError;
    setStatus(offline ? 'Không kết nối được server. Hãy kiểm tra cửa sổ chạy app còn mở không.' : error.message, 'err');
  } finally {
    busy = false;
    updateRun();
  }
}

function init() {
  $('nav').append(...TOOLS.map((t) => {
    if (t.group) return el('div', { className: 'group', textContent: t.group });
    const button = el('button', { type: 'button', textContent: t.name, onclick: () => selectTool(t.id) });
    button.dataset.id = t.id;
    return button;
  }));

  const drop = $('drop');
  $('picker').addEventListener('change', (e) => { addFiles(e.target.files); e.target.value = ''; });
  for (const type of ['dragenter', 'dragover']) {
    drop.addEventListener(type, (e) => { e.preventDefault(); drop.classList.add('over'); });
  }
  for (const type of ['dragleave', 'drop']) {
    drop.addEventListener(type, (e) => { e.preventDefault(); drop.classList.remove('over'); });
  }
  drop.addEventListener('drop', (e) => addFiles(e.dataTransfer.files));
  // thả trượt ra ngoài vùng chọn thì trình duyệt không được mở file đè lên trang
  for (const type of ['dragover', 'drop']) window.addEventListener(type, (e) => e.preventDefault());

  $('fields').addEventListener('submit', (e) => { e.preventDefault(); if (!$('run').disabled) run(); });
  $('run').addEventListener('click', run);

  const initial = location.hash.slice(1);
  selectTool(TOOLS.some((t) => t.id === initial) ? initial : 'merge');
}

init();
