export const shops = [
  { id: 'vkusvill', name: 'ВкусВилл' },
  { id: 'lenta', name: 'Лента' },
];

let settings = {};
let pendingSave = Promise.resolve();

function readBrowserPreference(key) {
  try {
    return JSON.parse(localStorage.getItem('meal-planner:' + key));
  } catch {
    return null;
  }
}

async function savePreference(key, value, importOnly = false) {
  const query = importOnly ? '?import=1' : '';
  const response = await fetch(`/api/shopping-settings/${key}${query}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ value }),
    keepalive: true,
  });
  if (!response.ok) throw new Error('Не удалось сохранить настройки покупок.');
  return (await response.json()).value;
}

export async function loadPreferences() {
  const response = await fetch('/api/shopping-settings');
  if (!response.ok) throw new Error('Не удалось загрузить настройки покупок.');
  settings = await response.json();
  for (const key of ['shopping-context', 'shopping-rules', 'shopping-links']) {
    const local = readBrowserPreference(key);
    if (!(key in settings) && local !== null) {
      settings[key] = await savePreference(key, local, true);
    }
  }
}

export function readPreference(key, fallback) {
  return settings[key] ?? fallback;
}

export function writePreference(key, value) {
  settings[key] = value;
  pendingSave = pendingSave.then(() => savePreference(key, value)).catch(() => {
    window.dispatchEvent(new Event('shopping-settings-save-error'));
  });
}

export function ingredientKey(name) {
  return name.toLocaleLowerCase('ru').trim().replace(/\s+/g, ' ');
}
