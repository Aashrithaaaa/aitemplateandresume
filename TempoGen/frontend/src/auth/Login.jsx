import { useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import "./Auth.css";

export default function Login() {
  const navigate = useNavigate();

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const submit = async () => {
    setError("");

    try {
      const res = await axios.post("http://127.0.0.1:8000/auth/login", {
        username,
        password,
      });

      localStorage.setItem("token", res.data.access_token);

      navigate("/");
    } catch (err) {
      if (err.response?.status === 404) {
        setError("Account does not exist");
      } else if (err.response?.status === 401) {
        setError("Incorrect password");
      } else {
        setError("Login failed");
      }
    }
  };

  return (
    <div className="auth-page">
      <div className="auth-card">
        <h2 className="auth-title">Login</h2>

        <input
          className="auth-input"
          placeholder="Username"
          onChange={(e) => setUsername(e.target.value)}
        />

        <input
          type="password"
          className="auth-input"
          placeholder="Password"
          onChange={(e) => setPassword(e.target.value)}
        />

        {error && (
          <div style={{ color: "red", marginBottom: 10 }}>{error}</div>
        )}

        <button className="auth-btn" onClick={submit}>
          Login
        </button>

        <div className="auth-footer">
          <div>
            Don’t have an account?{" "}
            <span
              style={{ cursor: "pointer" }}
              onClick={() => navigate("/signup")}
            >
              Create account
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}