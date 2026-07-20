const isbnInput = document.getElementById('isbn');
const traceBody = document.getElementById('traceBody');
const resultFormula = document.getElementById('resultFormula');
const statusPill = document.getElementById('statusPill');
const sampleSelect = document.getElementById('sampleSelect');

let debounceTimer = null;

async function loadSamples() {
  const res = await fetch('/api/samples');
  const samples = await res.json();

  const placeholderOpt = document.createElement('option');
  placeholderOpt.textContent = '— pilih judul buku —';
  placeholderOpt.value = '';
  sampleSelect.appendChild(placeholderOpt);

  samples.forEach(s => {
    const opt = document.createElement('option');
    opt.value = s.isbn;
    opt.textContent = s.title + ' (' + s.isbn + ')' + (s.expected ? '' : ' — kasus reject');
    sampleSelect.appendChild(opt);
  });
}

sampleSelect.addEventListener('change', () => {
  if (sampleSelect.value) {
    isbnInput.value = sampleSelect.value;
    validate(sampleSelect.value);
  }
});

async function validate(value) {
  if (!value) {
    traceBody.innerHTML = '<tr><td colspan="5"><span class="empty-note">Belum ada input — masukkan nomor ISBN di atas.</span></td></tr>';
    resultFormula.innerHTML = '&Sigma;(digit&#8320; &times; bobot&#8320;) mod 10 = &mdash;';
    statusPill.className = 'status-pill idle';
    statusPill.innerHTML = '<i class="status-dot"></i>MENUNGGU INPUT';
    return;
  }

  const res = await fetch('/api/validate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ isbn: value }),
  });
  const data = await res.json();
  render(data);
}

function render(data) {
  if (data.steps.length === 0) {
    traceBody.innerHTML = '<tr><td colspan="5"><span class="empty-note">' + (data.reject_reason || 'Belum ada input.') + '</span></td></tr>';
  } else {
    traceBody.innerHTML = data.steps.map(s => {
      const isCheck = s.position === 13;
      const tagClass = isCheck ? 'check-tag' : (s.weight === 1 ? '' : 'w3');
      return '<tr>' +
        '<td>' + s.position + '</td>' +
        '<td class="digit-cell">' + s.digit + '</td>' +
        '<td><span class="w-tag ' + tagClass + '">&times;' + s.weight + (isCheck ? ' (kontrol)' : '') + '</span></td>' +
        '<td>' + (s.digit * s.weight) + '</td>' +
        '<td>q' + s.position + ' = ' + s.running_sum_mod10 + '</td>' +
        '</tr>';
    }).join('');
  }

  resultFormula.innerHTML = data.complete
    ? '&Sigma;(digit&#8320; &times; bobot&#8320;) mod 10 = ' + data.final_sum
    : '&Sigma;(digit&#8320; &times; bobot&#8320;) mod 10 = &mdash;';

  if (!data.complete) {
    statusPill.className = 'status-pill idle';
    statusPill.innerHTML = '<i class="status-dot"></i>BELUM LENGKAP';
  } else if (data.accepted) {
    statusPill.className = 'status-pill accept';
    statusPill.innerHTML = '<i class="status-dot"></i>DITERIMA';
  } else {
    statusPill.className = 'status-pill reject';
    statusPill.innerHTML = '<i class="status-dot"></i>DITOLAK';
  }
}

isbnInput.addEventListener('input', () => {
  clearTimeout(debounceTimer);
  const value = isbnInput.value;
  debounceTimer = setTimeout(() => validate(value), 150);
});

loadSamples();
validate('');
