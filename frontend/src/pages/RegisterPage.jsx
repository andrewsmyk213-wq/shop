import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useRegisterMutation } from "../features/auth/useRegisterMutation.js";
import { emailError, passwordError } from "../features/auth/validators.js";
import { usePageMeta } from "../hooks/usePageMeta.js";

function RegisterPage() {
  const navigate = useNavigate();
  const registerMutation = useRegisterMutation();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});

  usePageMeta("Create an account", "Create a Shop account to check out faster and track orders.");

  function handleSubmit(event) {
    event.preventDefault();

    const errors = {
      fullName: fullName.trim() ? null : "Name is required",
      email: emailError(email),
      password: passwordError(password),
      confirmPassword: confirmPassword !== password ? "Passwords do not match" : null,
    };
    setFieldErrors(errors);
    if (Object.values(errors).some(Boolean)) return;

    registerMutation.mutate(
      { email, password, fullName },
      { onSuccess: () => navigate("/") }
    );
  }

  return (
    <div className="mx-auto max-w-sm px-4 py-10 animate-fade-in">
      <h1 className="text-xl font-semibold">Create an account</h1>

      <form onSubmit={handleSubmit} noValidate className="mt-6 space-y-4">
        <div>
          <label htmlFor="fullName" className="block text-sm font-medium">
            Full name
          </label>
          <input
            id="fullName"
            type="text"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
          {fieldErrors.fullName && <p className="mt-1 text-sm text-red-600">{fieldErrors.fullName}</p>}
        </div>

        <div>
          <label htmlFor="email" className="block text-sm font-medium">
            Email
          </label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
          {fieldErrors.email && <p className="mt-1 text-sm text-red-600">{fieldErrors.email}</p>}
        </div>

        <div>
          <label htmlFor="password" className="block text-sm font-medium">
            Password
          </label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
          {fieldErrors.password && <p className="mt-1 text-sm text-red-600">{fieldErrors.password}</p>}
        </div>

        <div>
          <label htmlFor="confirmPassword" className="block text-sm font-medium">
            Confirm password
          </label>
          <input
            id="confirmPassword"
            type="password"
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
            className="mt-1 w-full rounded border border-gray-300 px-3 py-2 text-sm"
          />
          {fieldErrors.confirmPassword && (
            <p className="mt-1 text-sm text-red-600">{fieldErrors.confirmPassword}</p>
          )}
        </div>

        {registerMutation.isError && (
          <p className="text-sm text-red-600">{registerMutation.error.message}</p>
        )}

        <button
          type="submit"
          disabled={registerMutation.isPending}
          className="w-full rounded bg-black px-4 py-2.5 text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98] disabled:opacity-50"
        >
          {registerMutation.isPending ? "Creating account…" : "Create account"}
        </button>
      </form>

      <p className="mt-4 text-sm text-gray-500">
        Already have an account?{" "}
        <Link to="/login" className="font-medium text-black hover:underline">
          Log in
        </Link>
      </p>
    </div>
  );
}

export default RegisterPage;
