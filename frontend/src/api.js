export async function api(path, method = 'GET', body, signal) {
  let response;
  try {
    response = await fetch('/api/v1' + path, {
      method, credentials: 'same-origin', signal,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error('serverError');
  }
  const data = await response.json().catch(() => null);
  if (!response.ok) throw new Error(data?.code || 'serverError');
  return data;
}

export function readableDigits(value) {
  return value.replace(/[٠-٩۰-۹０-９]/g, (digit) => String(digit.codePointAt(0) & 15));
}

export function readPreference(name, fallback) {
  try {
    return JSON.parse(localStorage.getItem('lamatho-' + name)) ?? fallback;
  } catch {
    return fallback;
  }
}

export function savePreference(name, value) {
  try {
    localStorage.setItem('lamatho-' + name, JSON.stringify(value));
  } catch {
    // Session state continues in memory when storage is unavailable.
  }
}
