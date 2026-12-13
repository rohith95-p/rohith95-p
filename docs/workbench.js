const target = new URLSearchParams(location.search).get('project');
const panels = [...document.querySelectorAll('[data-project-panel]')];
const links = [...document.querySelectorAll('[data-project-link]')];

function showProject(project) {
  const active = panels.find(panel => panel.dataset.projectPanel === project);
  if (!active) return;
  panels.forEach(panel => { panel.hidden = panel !== active; });
  links.forEach(link => {
    if (link.dataset.projectLink === project) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  });
}

if (target) showProject(target);
links.forEach(link => link.addEventListener('click', event => {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  history.pushState(null, '', link.href);
  showProject(link.dataset.projectLink);
  document.getElementById('lab-title').focus({ preventScroll: true });
  document.getElementById('lab').scrollIntoView({ behavior: 'instant' });
}));
window.addEventListener('popstate', () => {
  showProject(new URLSearchParams(location.search).get('project') || 'patchwright');
});

const plot = document.querySelector('.constellation');
plot.addEventListener('pointermove', event => {
  if (event.pointerType !== 'mouse') return;
  const bounds = plot.getBoundingClientRect();
  plot.style.setProperty('--pointer-x', ((event.clientX - bounds.left) / bounds.width * 100) + '%');
  plot.style.setProperty('--pointer-y', ((event.clientY - bounds.top) / bounds.height * 100) + '%');
});
plot.addEventListener('pointerleave', () => {
  plot.style.removeProperty('--pointer-x');
  plot.style.removeProperty('--pointer-y');
});

const fee = document.getElementById('trade-fee');
const grossTicks = [12, -6, 15, -8, 10, 3];
function updateTradingDemo() {
  const cost = Number(fee.value);
  let cumulative = 0;
  const points = [0, ...grossTicks.map(ticks => (cumulative += ticks - cost))];
  const low = Math.min(-30, ...points);
  const high = Math.max(40, ...points);
  const coordinates = points.map((ticks, index) =>
    `${15 + 48 * index},${100 - (ticks - low) / (high - low) * 84}`).join(' ');
  document.getElementById('curve').setAttribute('points', coordinates);
  const baseY = 100 - (0 - low) / (high - low) * 84;
  const baseline = document.getElementById('curve-zero');
  baseline.setAttribute('y1', baseY);
  baseline.setAttribute('y2', baseY);
  document.getElementById('fee-value').textContent = `${cost} ticks`;
  document.getElementById('trade-output').textContent =
    `${cumulative >= 0 ? '+' : ''}${cumulative} net ticks across six sample trades`;
}
fee.addEventListener('input', updateTradingDemo);
updateTradingDemo();

const cases = {
  own: ['200 · Allowed', 'A patient can read their own appointment.'],
  other: ['403 · Denied', 'The record belongs to a different patient.'],
  assigned: ['200 · Allowed', 'The clinician is assigned to this appointment.'],
  unsigned: ['401 · Sign-in required', 'The request has no authenticated identity.']
};
const roleSelect = document.getElementById('netra-case');
const netraOutput = document.getElementById('netra-output');
roleSelect.addEventListener('change', () => {
  const [status, explanation] = cases[roleSelect.value];
  netraOutput.querySelector('strong').textContent = status;
  netraOutput.querySelector('span').textContent = explanation;
});

const goals = {
  emergency: { name: 'Emergency fund', saved: 30000, target: 50000 },
  education: { name: 'Education fund', saved: 120000, target: 300000 },
  retirement: { name: 'Retirement fund', saved: 200000, target: 1000000 }
};
const goalSelect = document.getElementById('cyber-case');
const currency = new Intl.NumberFormat('en-IN', {
  style: 'currency', currency: 'INR', maximumFractionDigits: 0
});
goalSelect.addEventListener('change', () => {
  const {name, saved, target} = goals[goalSelect.value];
  const percent = Math.round(saved / target * 100);
  document.getElementById('goal-name').textContent = name;
  document.getElementById('goal-progress').value = percent;
  document.getElementById('goal-status').textContent =
    percent + '% funded · ' + currency.format(saved) + ' of ' + currency.format(target);
});
