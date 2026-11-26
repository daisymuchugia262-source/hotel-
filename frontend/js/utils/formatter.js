// frontend/js/utils/formatter.js
export const money = (v) => `KES ${Number(v).toFixed(2)}`;
export const date = (v) => new Date(v).toLocaleString();
