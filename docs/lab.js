const tabs = [...document.querySelectorAll('[role="tab"]')];
const prev = document.querySelector('#prev');
const next = document.querySelector('#next');
const step = document.querySelector('#step');
let position = 0;

function select(index, focus = false) {
  position = index;
  tabs.forEach((tab, i) => {
    const active = i === position;
    tab.setAttribute('aria-selected', String(active));
    tab.tabIndex = active ? 0 : -1;
    document.getElementById(tab.getAttribute('aria-controls')).hidden = !active;
  });
  prev.disabled = position === 0;
  next.disabled = position === tabs.length - 1;
  step.textContent = 'Step ' + (position + 1) + ' of ' + tabs.length;
  if (focus) tabs[position].focus();
}

tabs.forEach((tab, index) => {
  tab.addEventListener('click', () => select(index));
  tab.addEventListener('keydown', event => {
    const moves = {ArrowRight:(index + 1) % tabs.length, ArrowLeft:(index + tabs.length - 1) % tabs.length, Home:0, End:tabs.length - 1};
    if (!(event.key in moves)) return;
    event.preventDefault();
    select(moves[event.key], true);
  });
});
prev.addEventListener('click', () => select(position - 1, true));
next.addEventListener('click', () => select(position + 1, true));

const result = document.querySelector('#test-result code');
const comparisons = [...document.querySelectorAll('[data-result]')];
comparisons.forEach(button => button.addEventListener('click', () => {
  const after = button.dataset.result === 'after';
  const badge = document.createElement('span');
  badge.className = after ? 'success' : 'failure';
  badge.textContent = after ? 'PASS' : 'FAIL';
  result.replaceChildren(badge, after
    ? '\nThe empty cache raises the expected KeyError.'
    : '\nThe choice function’s exception reaches the caller.');
  comparisons.forEach(option => option.setAttribute('aria-pressed', String(option === button)));
}));
