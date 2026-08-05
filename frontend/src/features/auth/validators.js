const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function emailError(email) {
  if (!email.trim()) return "Email is required";
  if (!EMAIL_RE.test(email)) return "Enter a valid email address";
  return null;
}

export function passwordError(password) {
  if (!password) return "Password is required";
  if (password.length < 8) return "Password must be at least 8 characters";
  return null;
}
