(function (root) {
  'use strict';
  const defaults = ['Food', 'Transport', 'Housing', 'Utilities', 'Shopping', 'Health', 'Salary', 'Business', 'Other'];
  const fresh = () => ({ version: 1, currency: 'USD', categories: [...defaults], transactions: [], budgets: {} });
  function cents(value) {
    const s = String(value).trim();
    if (!/^\d+(?:\.\d{1,2})?$/.test(s)) return null;
    const [whole, fraction = ''] = s.split('.');
    const n = Number(whole) * 100 + Number(fraction.padEnd(2, '0'));
    return Number.isSafeInteger(n) && n > 0 ? n : null;
  }
  function validDate(date) { if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return false; const d = new Date(date + 'T00:00:00Z'); return !Number.isNaN(d.valueOf()) && d.toISOString().slice(0, 10) === date; }
  function validate(data) {
    if (!data || data.version !== 1 || !['USD','EUR','GBP','PKR'].includes(data.currency) || !Array.isArray(data.categories) || !data.categories.length || data.categories.some(x => typeof x !== 'string' || !x.trim() || x.length > 40) || new Set(data.categories).size !== data.categories.length || !Array.isArray(data.transactions) || !data.budgets || typeof data.budgets !== 'object' || Array.isArray(data.budgets)) return false;
    const ids = new Set();
    for (const t of data.transactions) { if (!t || typeof t.id !== 'string' || !t.id || ids.has(t.id) || !['income','expense'].includes(t.type) || !Number.isSafeInteger(t.amount) || t.amount <= 0 || !validDate(t.date) || !data.categories.includes(t.category) || typeof t.description !== 'string' || t.description.length > 100) return false; ids.add(t.id); }
    return Object.entries(data.budgets).every(([month, amount]) => /^\d{4}-(0[1-9]|1[0-2])$/.test(month) && Number.isSafeInteger(amount) && amount > 0);
  }
  function totals(transactions, month) { const result = { income: 0, expense: 0, categories: {} }; for (const t of transactions.filter(t => t.date.startsWith(month))) { result[t.type] += t.amount; if (t.type === 'expense') result.categories[t.category] = (result.categories[t.category] || 0) + t.amount; } return result; }
  const api = { fresh, cents, validDate, validate, totals }; if (typeof module !== 'undefined') module.exports = api; root.ExpenseCore = api;
})(typeof globalThis !== 'undefined' ? globalThis : window);
