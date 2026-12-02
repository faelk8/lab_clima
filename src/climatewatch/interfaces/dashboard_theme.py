"""Estilos e comportamento dos filtros do painel local."""

STYLE = """
:root {
  color-scheme: light;
  --ink: #101d2f;
  --muted: #4b6077;
  --line: #dbe5ef;
  --accent: #155bd7;
  --surface: #fff;
  font: 16px/1.5 system-ui, sans-serif;
  color: var(--ink);
  background: #f2f6fb;
}
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; }
header { background: linear-gradient(125deg, #101d36, #18395e 62%, #135977); color: white; }
.wrap { width: min(1180px, calc(100% - 2 * clamp(1rem, 4vw, 3rem))); margin-inline: auto; }
.hero { padding: clamp(1.5rem, 5vw, 3.75rem) 0 3.8rem; }
.brand { color: #bde5ff; font-size: .85rem; font-weight: 750; letter-spacing: .09em; }
h1 { margin: .3em 0 .12em; font-size: clamp(2rem, 5vw, 3.6rem);
     letter-spacing: -.045em; line-height: 1.05; }
.hero p { margin: .65rem 0 0; color: #dbeeff; }
main { position: relative; margin-top: -2rem; }
.card { min-width: 0; background: var(--surface); border: 1px solid var(--line);
        border-radius: 1.2rem; box-shadow: 0 8px 24px #152b4c09;
        padding: clamp(1rem, 2.4vw, 1.6rem); }
h2 { font-size: 1.18rem; letter-spacing: -.02em; margin: 0; }
p { margin: .4rem 0 0; }
.muted, .hint { color: var(--muted); font-size: .9rem; }
.filters { display: grid; grid-template-columns: 1.3fr 1fr 1fr auto;
           align-items: end; gap: .85rem; margin-top: 1rem; }
label { display: grid; gap: .35rem; font-size: .87rem; font-weight: 650; min-width: 0; }
select, input, button { font: inherit; width: 100%; min-height: 2.85rem; border-radius: .7rem; }
select, input { min-width: 0; padding: .55rem .65rem; color: var(--ink);
                background: #f8fbff; border: 1px solid #bdcbdb; }
button { padding: .55rem 1.15rem; cursor: pointer; border: 1px solid transparent;
         color: white; background: var(--accent); font-weight: 700; }
button:hover { background: #1049b0; }
:focus-visible { outline: 3px solid #1872e9; outline-offset: 3px; }
.hint { min-height: 1.4em; margin-top: .65rem; }
.notice { margin-top: .8rem; padding: .65rem .8rem; color: #623a08; background: #fff3dc;
          border-radius: .65rem; }
.metrics { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem;
           margin-block: 1rem; }
.metric { display: grid; gap: .25rem; border-top: 3px solid #3d83ec; }
.metric strong { font-size: clamp(1.35rem, 3vw, 2.15rem); letter-spacing: -.04em; }
.panels { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); gap: 1rem; }
.side { display: grid; gap: 1rem; align-content: start; min-width: 0; }
.chart-scroll, .table-scroll { overflow-x: auto; }
.chart-scroll { margin-top: .9rem; }
.chart { display: block; width: 100%; height: auto; }
.chart .axis { fill: var(--muted); font-size: 12px; }
.chart .grid { stroke: #dbe5ef; }
.chart rect { fill: #347ce3; }
.chart rect:hover { fill: #133f92; }
.map { width: 100%; height: auto; margin-top: .65rem; border-radius: .75rem;
       background: #edf5ff; }
.map text { fill: var(--ink); font-size: 15px; }
.details { margin-top: 1rem; }
table { width: 100%; min-width: 540px; border-collapse: collapse; margin-top: .75rem;
        font-variant-numeric: tabular-nums; }
th, td { padding: .65rem .7rem; border-bottom: 1px solid var(--line); text-align: left; }
thead { background: #eef5ff; }
tbody tr:hover { background: #f5f8fc; }
.empty { padding: 2rem 1rem; text-align: center; color: var(--muted); }
footer { padding: 1.5rem 0 2.5rem; color: var(--muted); font-size: .88rem; }
footer a { color: #124caf; }
@media (max-width: 800px) {
  .filters { grid-template-columns: 1fr 1fr; }
  .panels { grid-template-columns: 1fr; }
  .chart .axis { font-size: 18px; }
}
@media (max-width: 450px) {
  .filters > label:first-child, .filters > button { grid-column: 1 / -1; }
  .metrics { grid-template-columns: 1fr 1fr; gap: .6rem; }
  .metric:last-child { grid-column: 1 / -1; }
  .chart .axis { font-size: 23px; }
}
"""

FILTER_SCRIPT = """
const form = document.querySelector('.filters');
const locationField = form.elements.namedItem('location');
const start = form.elements.namedItem('start');
const end = form.elements.namedItem('end');
const hint = document.getElementById('period-hint');
const formatDate = (iso) => iso.split('-').reverse().join('/');
function updateLimits(reset) {
  const city = locationField.selectedOptions[0];
  const first = city.dataset.first;
  const last = city.dataset.last;
  for (const field of [start, end]) {
    field.disabled = !first;
    if (first) {
      field.min = first;
      field.max = last;
    } else {
      field.removeAttribute('min');
      field.removeAttribute('max');
    }
  }
  if (reset) {
    start.value = first || '';
    end.value = last || '';
  }
  hint.textContent = first
    ? `Dados disponíveis de ${formatDate(first)} a ${formatDate(last)}.`
    : 'Nenhuma data disponível para esta cidade.';
  checkOrder();
}
function checkOrder() {
  end.setCustomValidity(!end.disabled && start.value && end.value < start.value
    ? 'Escolha uma data final igual ou posterior à inicial.' : '');
}
locationField.addEventListener('change', () => updateLimits(true));
start.addEventListener('input', checkOrder);
end.addEventListener('input', checkOrder);
updateLimits(false);
"""
