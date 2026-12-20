const saveHistory = $('save');
function theme(dark) {
  document.documentElement.classList.toggle('dark', dark);
  $('theme').textContent = dark ? 'Light mode' : 'Dark mode';
}
theme((localStorage.getItem('theme') || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark');
$('theme').onclick = () => {
  const dark = !document.documentElement.classList.contains('dark');
  theme(dark);
  localStorage.setItem('theme', dark ? 'dark' : 'light');
};
saveHistory.checked = !$('history').hidden && localStorage.getItem('saveReviews') === 'yes';
saveHistory.onchange = () => localStorage.setItem('saveReviews', saveHistory.checked ? 'yes' : 'no');

let explanationId = 0;
async function explain(text, focus = false) {
  const id = ++explanationId;
  $('why').hidden = false;
  $('terms').textContent = 'Calculating…';
  $('excerpt').textContent = '';
  if (focus) $('why').scrollIntoView({block:'center'});
  try {
    const response = await fetch('/explain', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text})});
    if (!response.ok) throw Error();
    const {terms, spans} = await response.json();
    if (id !== explanationId) return;
    $('terms').textContent = terms.length ? '' : 'No matching vocabulary.';
    for (const {term, direction, weight} of terms) {
      const chip = document.createElement('mark');
      chip.className = direction;
      chip.textContent = term + ' · ' + names[direction] + ' ' + (weight > 0 ? '+' : '') + weight.toFixed(3);
      $('terms').append(chip);
    }
    for (const [piece, direction] of spans) {
      const el = document.createElement(direction ? 'mark' : 'span');
      el.className = direction || '';
      el.textContent = piece;
      $('excerpt').append(el);
    }
  } catch {
    if (id === explanationId) $('terms').textContent = 'Explanation unavailable.';
  }
}

function explainButton(row, tr) {
  const button = document.createElement('button');
  button.className = 'link';
  button.textContent = 'Explain';
  button.onclick = () => explain(row.text, true);
  tr.insertCell().append(button);
}

let page = 1, historyId = 0;
async function refreshHistory(target = 1) {
  if ($('history').hidden) return;
  const id = ++historyId;
  try {
    const response = await fetch('/history?page=' + target, {cache:'no-store'});
    if (!response.ok) throw Error();
    const data = await response.json();
    if (id !== historyId) return;
    page = data.page;
    const total = Object.values(data.counts).reduce((a,b)=>a+b,0);
    $('stats').replaceChildren();
    for (const [key,count] of Object.entries(data.counts)) {
      const card = document.createElement('div');
      const bar = document.createElement('progress');
      bar.max = total || 1;
      bar.value = count;
      bar.className = key;
      card.append(names[key] + ' · ' + count, bar);
      $('stats').append(card);
    }
    $('savedRows').replaceChildren();
    for (const row of data.rows) {
      const tr = $('savedRows').insertRow();
      for (const item of [new Date(row.created.replace(' ','T')+'Z').toLocaleString(), row.source, row.text, names[row.label], percent(row.fake_score)]) tr.insertCell().textContent = item;
      explainButton(row,tr);
    }
    $('savedTable').hidden = !total;
    $('status').textContent = total ? total + ' saved · Page ' + page + ' of ' + Math.ceil(total/10) : 'No saved reviews.';
    $('prev').disabled = page <= 1;
    $('next').disabled = page * 10 >= total;
    $('clear').disabled = !total;
  } catch {
    $('status').textContent = 'History unavailable.';
  }
}
$('prev').onclick = () => refreshHistory(page-1);
$('next').onclick = () => refreshHistory(page+1);
$('clear').onclick = async () => {
  if (!confirm('Delete all saved reviews and scores from this local database?')) return;
  try {
    const response = await fetch('/history', {method:'DELETE'});
    if (!response.ok) throw Error();
    $('why').hidden = true;
    $('excerpt').replaceChildren();
    $('terms').replaceChildren();
    explanationId++;
    refreshHistory();
  } catch {
    $('status').textContent = 'Could not clear history.';
  }
};
refreshHistory();
