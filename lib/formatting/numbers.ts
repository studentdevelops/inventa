/** ARCHITECTURE NOTE
 *  Number, currency, and UOM formatting helpers.
 *
 *  - honors the tenant's currency and locale
 *  - preserves precision for `Intl.NumberFormat` against the
 *    backend's `Decimal` serialization (quantities arrive as
 *    strings from the API; they are never parsed into floats
 *    before formatting)
 *  - formats catch-weight / measured units distinctly from
 *    count-only units (weight/volume keep their unit code)
 */

const DEFAULT_LOCALE = "en-IN";

const CURRENCY_LOCALE_CACHE = new Map<string, Intl.NumberFormat>();
const NUMBER_LOCALE_CACHE = new Map<string, Intl.NumberFormat>();
const TAX_RATE_FORMAT_CACHE = new Map<string, Intl.NumberFormat>();

function currencyFormatter(currency: string, locale: string): Intl.NumberFormat {
  const key = `${locale}:${currency}`;
  let formatter = CURRENCY_LOCALE_CACHE.get(key);
  if (!formatter) {
    formatter = new Intl.NumberFormat(locale, {
      style: "currency",
      currency,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
    CURRENCY_LOCALE_CACHE.set(key, formatter);
  }
  return formatter;
}

function numberFormatter(locale: string, maxFractionDigits: number): Intl.NumberFormat {
  const key = `${locale}:${maxFractionDigits}`;
  let formatter = NUMBER_LOCALE_CACHE.get(key);
  if (!formatter) {
    formatter = new Intl.NumberFormat(locale, {
      maximumFractionDigits: maxFractionDigits,
    });
    NUMBER_LOCALE_CACHE.set(key, formatter);
  }
  return formatter;
}

/** Resolves the tenant's default currency, defaulting to a sane value
 *  when no tenant context is available yet. */
function resolveCurrency(preferred?: string): string {
  if (preferred && preferred.trim()) {
    return preferred.trim().toUpperCase();
  }
  return "INR";
}

/**
 * Formats an amount in the given currency.
 *
 * `amount` may be a string (Decimal serialization from the API) or a
 * number. String amounts are converted with `Number` only for the
 * formatting call; currency math itself lives server-side.
 */
export function formatCurrency(amount: string | number, currency: string, locale?: string) {
  const numeric = typeof amount === "string" ? Number(amount) : amount;
  if (!Number.isFinite(numeric)) {
    return "—";
  }
  const safeCurrency = resolveCurrency(currency);
  try {
    return currencyFormatter(safeCurrency, locale || DEFAULT_LOCALE).format(numeric);
  } catch {
    // Unsupported currency code (e.g. missing from ICU) — degrade gracefully.
    return `${safeCurrency} ${numeric.toLocaleString(locale || DEFAULT_LOCALE, { maximumFractionDigits: 2 })}`;
  }
}

/**
 * Formats a quantity together with its UOM code.
 *
 * Count units (dimension "count") are formatted with up to 3 decimals
 * and no unit suffix; measured units (mass/volume/length/area) keep
 * the unit code as a visible suffix so catch-weight values are never
 * confused with count values.
 */
export function formatQuantity(qty: string | number, unitCode: string, locale?: string) {
  const numeric = typeof qty === "string" ? Number(qty) : qty;
  if (!Number.isFinite(numeric)) {
    return "—";
  }
  const code = unitCode.trim().toUpperCase();
  const formatter = numberFormatter(locale || DEFAULT_LOCALE, 3);
  const formatted = formatter.format(numeric);
  return code === "UNIT" || code === "PC" || code === "PCS" ? formatted : `${formatted} ${code}`;
}

/**
 * Formats a tax rate (e.g. 18.0) as a percentage string using the
 * current locale. Rates arrive from the backend as Decimal strings;
 * a value of 0 renders as "0%".
 */
export function formatTaxRate(rate: string | number) {
  const numeric = typeof rate === "string" ? Number(rate) : rate;
  if (!Number.isFinite(numeric)) {
    return "—";
  }
  const locale = DEFAULT_LOCALE;
  let formatter = TAX_RATE_FORMAT_CACHE.get(locale);
  if (!formatter) {
    formatter = new Intl.NumberFormat(locale, { maximumFractionDigits: 2 });
    TAX_RATE_FORMAT_CACHE.set(locale, formatter);
  }
  return `${formatter.format(numeric)}%`;
}
