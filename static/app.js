let debounceTimer = null;

// ── CONVERTER ─────────────────────────────────────────────────────────────────
function onAmountChange() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(convert, 400);
}

function onCurrencyChange() {
  convert();
  loadRates();
}

function setAmount(val) {
  document.getElementById('amount').value = val;
  convert();
}

function swapCurrencies() {
  const fromEl = document.getElementById('fromCur');
  const toEl   = document.getElementById('toCur');
  const tmp    = fromEl.value;
  fromEl.value = toEl.value;
  toEl.value   = tmp;
  convert();
  loadRates();
}

async function convert() {
  const amount  = parseFloat(document.getElementById('amount').value);
  const from    = document.getElementById('fromCur').value;
  const to      = document.getElementById('toCur').value;
  const result  = document.getElementById('resultValue');
  const rateEl  = document.getElementById('rateText');
  const updated = document.getElementById('lastUpdated');
  const errBox  = document.getElementById('errorBox');
  const resBox  = document.getElementById('resultBox');

  errBox.classList.remove('visible');

  if (!amount || isNaN(amount) || amount <= 0) {
    result.textContent = '—';
    rateEl.textContent = 'Enter an amount to convert';
    updated.textContent = '';
    return;
  }

  resBox.classList.add('loading', 'pulsing');
  result.textContent = '…';

  try {
    const res  = await fetch(`/convert?amount=${amount}&from=${from}&to=${to}`);
    const data = await res.json();

    resBox.classList.remove('loading', 'pulsing');

    if (data.error) {
      errBox.textContent = '⚠ ' + data.error;
      errBox.classList.add('visible');
      result.textContent = '—';
      rateEl.textContent = '';
      return;
    }

    const fmt = (n, cur) => new Intl.NumberFormat('en-US', {
      style: 'currency', currency: cur, maximumFractionDigits: 4
    }).format(n);

    result.textContent = fmt(data.result, data.to);

    // Trigger pop animation
    resBox.classList.remove('pop');
    void resBox.offsetWidth;
    resBox.classList.add('pop');

    rateEl.textContent =
      `${data.from_flag} 1 ${data.from} = ${data.to_flag} ${data.rate.toFixed(4)} ${data.to}`;
    updated.textContent = 'Updated ' + data.last_updated + ' UTC';

  } catch (e) {
    resBox.classList.remove('loading', 'pulsing');
    errBox.textContent = '⚠ Network error. Please try again.';
    errBox.classList.add('visible');
    result.textContent = '—';
  }
}

// ── RATES TABLE ───────────────────────────────────────────────────────────────
async function loadRates() {
  const base    = document.getElementById('baseCur').value;
  const grid    = document.getElementById('ratesGrid');
  const updEl   = document.getElementById('ratesUpdated');

  grid.innerHTML = '<div class="rates-loading pulsing">Loading rates…</div>';

  try {
    const res  = await fetch(`/rates?base=${base}`);
    const data = await res.json();

    if (data.error) {
      grid.innerHTML = `<div class="rates-loading" style="color:#ff6c8a">⚠ ${data.error}</div>`;
      return;
    }

    grid.innerHTML = '';
    Object.entries(data.rates)
      .filter(([code]) => code !== base)
      .sort(([,a],[,b]) => a.name.localeCompare(b.name))
      .forEach(([code, info]) => {
        const item = document.createElement('div');
        item.className = 'rate-item';
        item.title = `Click to convert to ${code}`;
        item.innerHTML = `
          <div class="rate-item-top">
            <span class="rate-flag">${info.flag}</span>
            <span class="rate-code">${code}</span>
          </div>
          <div class="rate-name">${info.name}</div>
          <div class="rate-value">${formatRate(info.rate)}</div>
        `;
        // Clicking a rate sets it as the "to" currency and converts
        item.addEventListener('click', () => {
          document.getElementById('fromCur').value = base;
          document.getElementById('toCur').value   = code;
          convert();
          window.scrollTo({ top: 0, behavior: 'smooth' });
        });
        grid.appendChild(item);
      });

    updEl.textContent = 'Rates as of ' + data.last_updated + ' UTC';

  } catch (e) {
    grid.innerHTML = '<div class="rates-loading" style="color:#ff6c8a">⚠ Network error</div>';
  }
}

function formatRate(rate) {
  if (rate >= 1000) return rate.toFixed(0);
  if (rate >= 1)    return rate.toFixed(4);
  return rate.toFixed(6);
}

// ── INIT ──────────────────────────────────────────────────────────────────────
convert();
loadRates();
