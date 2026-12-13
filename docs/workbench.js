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
  document.getElementById('lab-title').focus();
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

const calendar = document.getElementById('calendar');
const details = document.getElementById('activity-detail');
const source = 'https://raw.githubusercontent.com/rohith95-p/rohith95-p/main/docs/activity.json';
const dayFormat = new Intl.DateTimeFormat(undefined, {
  dateStyle: 'long', timeZone: 'UTC'
});

async function readActivity(url) {
  const response = await fetch(url);
  if (!response.ok) throw new Error('Activity data unavailable');
  const data = await response.json();
  if (!Array.isArray(data.days) || !data.days.length) throw new Error('Empty activity data');
  return data.days;
}

async function displayActivity() {
  const days = await readActivity(source).catch(() => readActivity('activity.json'));
  const beginning = new Date(days[0][0] + 'T00:00:00Z').getUTCDay();
  const fragment = document.createDocumentFragment();
  const total = days.reduce((sum, [, count]) => sum + count, 0);
  document.getElementById('activity-count').textContent =
    `${total.toLocaleString()} contributions displayed by GitHub`;
  const buttons = days.map(([date, count, level], index) => {
    const cell = document.createElement('button');
    const label = `${dayFormat.format(new Date(date + 'T00:00:00Z'))} · ${count} ${count === 1 ? 'contribution' : 'contributions'}`;
    const position = index + beginning;
    cell.type = 'button';
    cell.className = `day level-${level}`;
    cell.style.gridRow = position % 7 + 1;
    cell.style.gridColumn = Math.floor(position / 7) + 1;
    cell.title = label;
    cell.setAttribute('aria-label', label);
    cell.tabIndex = index === days.length - 1 ? 0 : -1;
    cell.addEventListener('focus', () => { details.textContent = label; });
    cell.addEventListener('click', () => { details.textContent = label; });
    fragment.append(cell);
    return cell;
  });
  calendar.replaceChildren(fragment);
  calendar.addEventListener('keydown', event => {
    const offsets = { ArrowLeft: -7, ArrowRight: 7, ArrowUp: -1, ArrowDown: 1 };
    const offset = offsets[event.key];
    if (offset === undefined) return;
    const current = buttons.indexOf(document.activeElement);
    const next = buttons[current + offset];
    if (!next) return;
    event.preventDefault();
    buttons[current].tabIndex = -1;
    next.tabIndex = 0;
    next.focus();
  });
}

displayActivity().catch(() => {
  details.textContent = 'The calendar is temporarily unavailable. View the activity on GitHub.';
});
