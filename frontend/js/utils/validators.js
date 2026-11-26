export const required = (value) => String(value ?? "").trim().length > 0;
export const positiveNumber = (value) => Number.isFinite(Number(value)) && Number(value) > 0;
export const email = (value) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(value));
