import axios from "axios";

const TOKEN_KEY = "bizscout_token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t) => localStorage.setItem(TOKEN_KEY, t),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "",
  timeout: 30000,
});

api.interceptors.request.use((config) => {
  const token = tokenStore.get();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (r) => r,
  (error) => {
    const url = error.config?.url || "";
    if (error.response?.status === 401 && !url.includes("/auth/login")) {
      tokenStore.clear();
      window.dispatchEvent(new Event("bizscout:unauthorized"));
    }
    return Promise.reject(error);
  }
);

/** Turn any Axios/FastAPI error into a readable message. */
export function errorMessage(error, fallback = "Something went wrong. Please try again.") {
  if (!error.response) return error.code === "ECONNABORTED" ? "The request timed out." : "Cannot reach the server. Is the backend running?";
  const detail = error.response.data?.detail;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((d) => `${(d.loc || []).filter((x) => x !== "body").join(".")}: ${(d.msg || "").replace("Value error, ", "")}`)
      .join("; ");
  }
  if (error.response.status >= 500) return `Server error (${error.response.status}). Check that the backend terminal is running on port 8000 and read its error output.`;
  return fallback;
}

/** Map FastAPI 422 details to { fieldName: message } for inline form errors. */
export function fieldErrors(error) {
  const out = {};
  const detail = error.response?.data?.detail;
  if (Array.isArray(detail)) {
    detail.forEach((d) => {
      const key = (d.loc || []).filter((x) => x !== "body" && x !== "business").pop();
      if (key) out[key] = (d.msg || "").replace("Value error, ", "");
    });
  }
  return out;
}

export default api;