const statusLabels = { all: '全部延遲', unassigned: '未分派', assigned: '已分派', running: '執行中' };
let currentStatus = 'all';
let lastAlertSignature = '';
let latestGroups = { unassigned: [], assigned: [], running: [] };

const refreshSeconds = Number(document.body.dataset.refreshSeconds || 180);
const taskGrid = document.getElementById('taskGrid');
const alertBanner = document.getElementById('alertBanner');
const connectionState = document.getElementById('connectionState');
const lastChecked = document.getElementById('lastChecked');

function flattenGroups(groups) {
  return Object.values(groups).flat();
}

function setCounts(groups) {
  const total = flattenGroups(groups).length;
  document.getElementById('count-all').textContent = total;
  for (const key of ['unassigned', 'assigned', 'running']) {
    document.getElementById(`count-${key}`).textContent = groups[key]?.length || 0;
  }
}

function taskCard(task) {
  const time = new Date(task.task_time).toLocaleString('zh-TW', { hour12: false });
  return `<article class="card">
    <h2>${task.status_label}<span class="badge">逾時 ${task.overdue_minutes} 分</span></h2>
    <div class="meta">
      <span><strong>任務：</strong>${task.title || task.id}</span>
      <span><strong>時間：</strong>${time}</span>
      <span><strong>等待：</strong>${task.delay_minutes} 分 / 允許 ${task.allowed_minutes} 分</span>
      ${task.location ? `<span><strong>地點：</strong>${task.location}</span>` : ''}
      ${task.assignee ? `<span><strong>人員：</strong>${task.assignee}</span>` : ''}
    </div>
    <p class="reason">${task.reason}</p>
  </article>`;
}

function render(groups) {
  const tasks = currentStatus === 'all' ? flattenGroups(groups) : (groups[currentStatus] || []);
  if (tasks.length === 0) {
    taskGrid.innerHTML = `<div class="empty">目前沒有「${statusLabels[currentStatus]}」延遲訊息。</div>`;
    return;
  }
  taskGrid.innerHTML = tasks.map(taskCard).join('');
}

function notifyIfNeeded(groups) {
  const tasks = flattenGroups(groups);
  const signature = tasks.map((task) => `${task.id}:${task.overdue_minutes}`).sort().join('|');
  if (!tasks.length || signature === lastAlertSignature) return;
  lastAlertSignature = signature;

  const message = `發現 ${tasks.length} 筆傳送任務延遲，請立即確認。`;
  alertBanner.textContent = message;
  alertBanner.classList.remove('hidden');

  if ('Notification' in window && Notification.permission === 'granted') {
    new Notification('E-Porter 延遲警示', { body: message });
  } else {
    window.alert(message);
  }
}

async function refreshDelays() {
  connectionState.textContent = '檢查中...';
  connectionState.className = 'status-pill';
  try {
    const response = await fetch('/api/delays', { cache: 'no-store' });
    const payload = await response.json();
    if (!payload.ok) throw new Error(payload.error || '監測失敗');
    latestGroups = payload.groups;
    setCounts(latestGroups);
    render(latestGroups);
    notifyIfNeeded(latestGroups);
    connectionState.textContent = '監測正常';
    connectionState.classList.add('ok');
    lastChecked.textContent = `最後檢查：${new Date(payload.checked_at).toLocaleString('zh-TW', { hour12: false })}`;
    if (payload.total === 0) alertBanner.classList.add('hidden');
  } catch (error) {
    connectionState.textContent = '監測錯誤';
    connectionState.classList.add('error');
    alertBanner.textContent = `無法取得延遲資料：${error.message}`;
    alertBanner.classList.remove('hidden');
  }
}

document.querySelectorAll('.summary').forEach((button) => {
  button.addEventListener('click', () => {
    currentStatus = button.dataset.status;
    document.querySelectorAll('.summary').forEach((item) => item.classList.toggle('active', item === button));
    render(latestGroups);
  });
});

document.getElementById('notifyButton').addEventListener('click', async () => {
  if ('Notification' in window) await Notification.requestPermission();
});
document.getElementById('refreshButton').addEventListener('click', refreshDelays);

refreshDelays();
setInterval(refreshDelays, refreshSeconds * 1000);
