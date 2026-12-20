const $ = id => document.getElementById(id);
const names = {fake:'Generated', real:'Original', unknown:'Unscored'};
const percent = score => score == null ? '—' : (100 * score).toFixed(1) + '%';
let bulk = false, rows = [], generation = 0;

function reset() {
  generation++;
  explanationId++;
  $('why').hidden = true;
  rows = [];
  $('results').hidden = $('chart').hidden = true;
  $('error').textContent = '';
  $('value').textContent = '—';
  $('ring').style.background = '';
  $('title').textContent = bulk ? 'Class distribution' : 'Generated text score';
  $('details').textContent = bulk ? 'Upload reviews to see class counts and the score distribution.' :
    'Analyze a review to see how closely its wording resembles generated text.';
  $('run').disabled = false;
  $('run').textContent = bulk ? 'Analyze CSV →' : 'Analyze review →';
}

function switchMode(mode) {
  bulk = mode;
  $('single').setAttribute('aria-pressed', !bulk);
  $('bulk').setAttribute('aria-pressed', bulk);
  $('manual').hidden = $('review').disabled = bulk;
  $('upload').hidden = $('file').disabled = !bulk;
  $('file').required = bulk;
  reset();
}

$('single').onclick = () => switchMode(false);
$('bulk').onclick = () => switchMode(true);
$('review').oninput = $('file').onchange = reset;
$('example').onclick = () => {
  $('review').value = 'The lid fits well, but it started leaking after two weeks.';
  reset();
};

function show() {
  const first = rows[0];
  const counts = {fake:0, real:0, unknown:0};
  const bins = [0,0,0,0,0];
  const body = document.querySelector('#results tbody');
  body.replaceChildren();
  rows.forEach((r,i) => {
    counts[r.label]++;
    if (r.fake_score != null) bins[Math.min(4, Math.floor(r.fake_score * 5))]++;
    const tr = body.insertRow();
    for (const v of [i+1,r.text,names[r.label],percent(r.fake_score)]) tr.insertCell().textContent = v;
    explainButton(r,tr);
  });
  const generated = bulk ? counts.fake / rows.length : first.fake_score;
  const scored = bulk ? 1 - counts.unknown / rows.length : generated == null ? 0 : 1;
  $('ring').style.background = 'conic-gradient(#354bd5 '+generated*360+'deg, #18a48d 0deg '+scored*360+'deg, #e8ecf5 0deg)';
  $('value').textContent = bulk ? rows.length : percent(generated);
  $('details').replaceChildren();
  if (bulk) {
    for (const [key,color] of [['fake','#354bd5'],['real','#087460'],['unknown','#52617a']]) {
      const line = document.createElement('b');
      line.style.color = color;
      line.textContent = names[key] + ' · ' + counts[key];
      $('details').append(line);
    }
    $('bars').replaceChildren();
    bins.forEach((count,i) => {
      const bar = document.createElement('div');
      const fill = document.createElement('span');
      fill.style.height = 54 * count / Math.max(1,...bins) + 'px';
      bar.append(String(count), fill, i*20+'–'+(i+1)*20+'%');
      $('bars').append(bar);
    });
    $('chart').hidden = false;
  } else {
    $('details').textContent = generated == null ? 'No matching vocabulary. Try a longer English review.' :
      'Closest class · ' + names[first.label];
  }
  $('results').hidden = false;
}

$('entry').onsubmit = async event => {
  event.preventDefault();
  reset();
  const id = generation;
  const text = $('review').value;
  const form = new FormData();
  if (bulk) form.append('file', $('file').files[0]);
  $('run').disabled = true;
  $('run').textContent = 'Analyzing…';
  try {
    const headers = bulk ? {} : {'Content-Type':'application/json'};
    if (saveHistory.checked) headers['X-Save-History'] = 'yes';
    const response = await fetch(bulk ? '/batch' : '/predict', {
      method:'POST', headers,
      body:bulk ? form : JSON.stringify({text})
    });
    const data = await response.json();
    if (response.ok && headers['X-Save-History']) refreshHistory();
    if (generation !== id) return;
    reset();
    if (!response.ok) {
      $('error').textContent = data.error || 'Unable to analyze input.';
      return;
    }
    rows = bulk ? data.rows : [{text,...data}];
    show();
    if (!bulk) explain(text);
  } catch {
    if (generation !== id) return;
    reset();
    $('error').textContent = 'Could not reach the analysis service.';
  }
};

function csvCell(value) {
  let s = String(value ?? '');
  if (/^\s*[=+@\-\t\r\n]/.test(s)) s = "'" + s;
  return '"' + s.replaceAll('"','""') + '"';
}

function download(format) {
  const records = rows.map(r => ({text:r.text, predicted_class:names[r.label], generated_score:r.fake_score}));
  const csv = format === 'csv';
  const content = csv ? '\uFEFFtext,predicted_class,generated_score\r\n' +
    records.map(r => Object.values(r).map(csvCell).join(',')).join('\r\n') : JSON.stringify(records,null,2);
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([content], {type:csv?'text/csv;charset=utf-8':'application/json'}));
  a.download = 'review-analysis.' + format;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
}
$('csv').onclick = () => download('csv');
$('json').onclick = () => download('json');

if ($('pdf')) $('pdf').onclick = async () => {
  const button = $('pdf');
  button.disabled = true;
  $('error').textContent = '';
  try {
    const response = await fetch('/report', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify(rows.map(row => row.text))
    });
    if (!response.ok) throw Error();
    const link = document.createElement('a');
    link.href = URL.createObjectURL(await response.blob());
    link.download = 'review-analysis.pdf';
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 30000);
  } catch {
    $('error').textContent = 'Could not create the PDF. Please retry.';
  } finally {
    button.disabled = false;
  }
};
