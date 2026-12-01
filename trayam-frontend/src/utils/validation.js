/** Strip spaces, dashes, parentheses from a phone-like string. */
export function digitsOnly(value) {
  return String(value || "").replace(/\D/g, "");
}

/**
 * Indian mobile validation.
 * Accepts 10-digit numbers starting 6–9, optional +91 / 91 / 0 prefix.
 */
export function normalizeIndianMobile(value) {
  let digits = digitsOnly(value);
  if (digits.startsWith("91") && digits.length === 12) {
    digits = digits.slice(2);
  } else if (digits.startsWith("0") && digits.length === 11) {
    digits = digits.slice(1);
  }
  return digits;
}

export function isValidIndianMobile(value) {
  const digits = normalizeIndianMobile(value);
  return /^[6-9]\d{9}$/.test(digits);
}

export function phoneError(value, { required = true } = {}) {
  const raw = String(value || "").trim();
  if (!raw) {
    return required ? "validation.phoneRequired" : "";
  }
  if (!isValidIndianMobile(raw)) {
    return "validation.phoneInvalid";
  }
  return "";
}

/** Parse DOB from ISO or common day-month-year text. */
export function parseDateOfBirth(value) {
  const raw = String(value || "").trim();
  if (!raw) return null;

  if (/^\d{4}-\d{2}-\d{2}$/.test(raw)) {
    const d = new Date(`${raw}T00:00:00`);
    return Number.isNaN(d.getTime()) ? null : d;
  }

  const slash = raw.match(/^(\d{1,2})[\/\-.](\d{1,2})[\/\-.](\d{4})$/);
  if (slash) {
    const day = Number(slash[1]);
    const month = Number(slash[2]);
    const year = Number(slash[3]);
    const d = new Date(year, month - 1, day);
    if (
      d.getFullYear() === year &&
      d.getMonth() === month - 1 &&
      d.getDate() === day
    ) {
      return d;
    }
    return null;
  }

  const d = new Date(raw);
  return Number.isNaN(d.getTime()) ? null : d;
}

export function dateOfBirthError(value) {
  const raw = String(value || "").trim();
  if (!raw) return "validation.dobRequired";

  const d = parseDateOfBirth(raw);
  if (!d) return "validation.dobInvalid";

  const now = new Date();
  if (d > now) return "validation.dobFuture";

  const ageYears = (now - d) / (365.25 * 24 * 60 * 60 * 1000);
  if (ageYears > 120) return "validation.dobUnlikely";
  return "";
}

export function requiredTextError(value, key) {
  if (!String(value || "").trim()) return key;
  return "";
}

/** ABHA is optional; if present must be 14 digits. */
export function abhaError(value) {
  const raw = String(value || "").trim();
  if (!raw) return "";
  const digits = digitsOnly(raw);
  if (digits.length !== 14) return "validation.abhaInvalid";
  return "";
}

export function validateBasicDetails(card) {
  const errors = {};
  const name = requiredTextError(card?.name, "validation.nameRequired");
  if (name) errors.name = name;

  const dob = dateOfBirthError(card?.dateOfBirth);
  if (dob) errors.dateOfBirth = dob;

  if (!card?.bloodGroup) errors.bloodGroup = "validation.bloodRequired";

  const abha = abhaError(card?.abha);
  if (abha) errors.abha = abha;

  const address = requiredTextError(card?.homeAddress, "validation.addressRequired");
  if (address) errors.homeAddress = address;

  return errors;
}

export function validateEmergencyContacts(contacts) {
  const errors = {};
  const list = contacts?.length ? contacts : [{}];

  list.forEach((contact, index) => {
    const name = requiredTextError(contact?.name, "validation.contactNameRequired");
    if (name) errors[`contactName-${index}`] = name;

    const phone = phoneError(contact?.phone, { required: true });
    if (phone) errors[`contactPhone-${index}`] = phone;
  });

  if (!list[0]?.name?.trim() && !list[0]?.phone?.trim()) {
    errors.contacts = "validation.contactsRequired";
  }

  return errors;
}
