const targetsEl = document.querySelector('#targets');
const form = document.querySelector('#targetForm');
const message = document.querySelector('#message');

async function loadSystem() {
  const response = await fetch('/api/system');
  if (!response.ok) throw new Error('Не удалось получить метрики');
  const data = await response.json();
  document.querySelector('#cpu').textContent = `${data.cpu_percent.toFixed(1)}%`;
  document.querySelector('#memory').textContent = `${data.memory_percent.toFixed(1)}%`;
  document.querySelector('#ram').textContent = `${data.memory_used_mb} / ${data.memory_total_mb} МБ`;
}

async function loadTargets() {
  targetsEl.innerHTML = '';
  const response = await fetch('/api/targets');
  if (!response.ok) throw new Error('Не удалось получить список');
  const targets = await response.json();
  if (!targets.length) {
    targetsEl.innerHTML = '<p class="message">Сайтов пока нет. Добавьте первый адрес.</p>';
    return;
  }
  targets.forEach((target) => {
    const card = document.createElement('article');
    card.className = 'target';
    const state = target.online ? 'online' : 'offline';
    card.innerHTML = `
      <div><strong></strong><br><small></small></div>
      <span class="status ${state}">${target.online ? 'Онлайн' : 'Офлайн'}</span>
      <span>${target.latency_ms ? `${target.latency_ms} мс` : '—'}</span>
      <span>${target.status_code ?? 'Нет ответа'}</span>
      <button class="delete" type="button">Удалить</button>`;
    card.querySelector('strong').textContent = target.name;
    card.querySelector('small').textContent = target.url;
    card.querySelector('.delete').addEventListener('click', () => deleteTarget(target.id));
    targetsEl.appendChild(card);
  });
}

async function deleteTarget(id) {
  message.textContent = '';
  const response = await fetch(`/api/targets/${encodeURIComponent(id)}`, { method: 'DELETE' });
  if (!response.ok) message.textContent = 'Не удалось удалить объект';
  await refresh();
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  message.textContent = '';
  const payload = { name: document.querySelector('#targetName').value, url: document.querySelector('#targetUrl').value };
  const response = await fetch('/api/targets', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const data = await response.json();
    message.textContent = data.detail || 'Не удалось добавить объект';
    return;
  }
  form.reset();
  await refresh();
});

async function refresh() {
  try { await Promise.all([loadSystem(), loadTargets()]); }
  catch (error) { message.textContent = error.message; }
}

document.querySelector('#refreshBtn').addEventListener('click', refresh);
refresh();
setInterval(refresh, 30000);
