import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useLoginMutation } from "../features/auth/useLoginMutation.js";
import { emailError, passwordError } from "../features/auth/validators.js";
import { usePageMeta } from "../hooks/usePageMeta.js";

function LoginPage() {
  const navigate = useNavigate();
  const loginMutation = useLoginMutation();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState({});

  usePageMeta("Log in", "Log in to your Shop account.");

  function handleSubmit(event) {
    event.preventDefault();

    const errors = {
      email: emailError(email),
      password: passwordError(password),
    };
    setFieldErrors(errors);
    if (errors.email || errors.password) return;

    loginMutation.mutate(
      { email, password },
      { onSuccess: () => navigate("/") }
    );
  }

  return (
    <div className="mx-auto max-w-sm px-4 py-10 animate-fade-in">
      <h1 className="text-xl font-semibold">Log in</h1>

      <form onSubmit={handleSubmit} noValidate className="mt-6 space-y-4">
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

        {loginMutation.isError && (
          <p className="text-sm text-red-600">{loginMutation.error.message}</p>
        )}

        <button
          type="submit"
          disabled={loginMutation.isPending}
          className="w-full rounded bg-black px-4 py-2.5 text-sm font-medium text-white hover:bg-gray-800 shadow-soft hover:shadow-elevated transition-all duration-200 active:scale-[0.98] disabled:opacity-50"
        >
          {loginMutation.isPending ? "Logging in…" : "Log in"}
        </button>
      </form>

      <p className="mt-4 text-sm text-gray-500">
        Don't have an account?{" "}
        <Link to="/register" className="font-medium text-black hover:underline">
          Register
        </Link>
      </p>
    </div>
  );
}

export default LoginPage;
