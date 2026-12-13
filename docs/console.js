const consoleForm = document.getElementById('console-form');
const commandInput = document.getElementById('command');
const consoleText = document.getElementById('console-text');
const consoleLinks = document.getElementById('console-links');

const responses = new Map([
  ['help', {
    text: 'whoami   Introduce me\nprojects Open the four project demos\nstack    Show the tools I work with\ncontact  Show my public profiles'
  }],
  ['whoami', {
    text: 'Rohith Panduru\nSoftware developer and B.Tech. AI/ML student at Universal AI University.'
  }],
  ['projects', {
    text: 'Four projects you can try in this browser.',
    links: [
      ['Patchwright', '?project=patchwright#lab'],
      ['Ultra Core', '?project=ultra-core#lab'],
      ['NETRA', '?project=netra#lab'],
      ['Cyber Creepers', '?project=cyber-creepers#lab']
    ]
  }],
  ['stack', {
    text: 'APIs and data: Python, FastAPI, PostgreSQL, Supabase\nAI: NVIDIA Nemotron via Nebius\nTesting: pytest and GitHub Actions\nTrading research: MQL5 and MetaTrader 5'
  }],
  ['contact', {
    text: 'Connect through these public profiles.',
    links: [
      ['LinkedIn', 'https://www.linkedin.com/in/panduru-venkata-rohith-15440b333/'],
      ['Hugging Face', 'https://huggingface.co/rohith-panduru'],
      ['GitHub', 'https://github.com/rohith95-p']
    ]
  }]
]);

function runCommand(value) {
  const command = value.trim().toLowerCase() || 'help';
  const response = responses.get(command);
  consoleText.textContent = '> ' + command + '\n\n' + (response?.text ?? 'Unknown command. Run help to see the available commands.');
  const links = (response?.links ?? []).map(([label, url]) => {
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.textContent = label + ' ↗';
    return anchor;
  });
  consoleLinks.replaceChildren(...links);
}

consoleForm.addEventListener('submit', event => {
  event.preventDefault();
  runCommand(commandInput.value);
});

document.querySelectorAll('[data-command]').forEach(button => {
  button.addEventListener('click', () => {
    commandInput.value = button.dataset.command;
    runCommand(button.dataset.command);
  });
});
