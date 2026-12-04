import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { authService } from "../services";
import { tokenStore } from "../services/api";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(!!tokenStore.get());

  const refresh = useCallback(async () => {
    try {
      setUser(await authService.me());
    } catch {
      tokenStore.clear();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (tokenStore.get()) refresh();
    const onUnauthorized = () => setUser(null);
    window.addEventListener("bizscout:unauthorized", onUnauthorized);
    return () => window.removeEventListener("bizscout:unauthorized", onUnauthorized);
  }, [refresh]);

  const acceptSession = (res) => {
    tokenStore.set(res.access_token);
    setUser(res.user);
    return res.user;
  };

  const login = async (email, password) => acceptSession(await authService.login(email, password));
  const quickStart = async (business) => acceptSession(await authService.quickStart(business));
  const register = async (payload) => acceptSession(await authService.register(payload));
  const logout = () => {
    tokenStore.clear();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, quickStart, logout, refresh, isAdmin: user?.role === "admin" }}>
      {children}
    </AuthContext.Provider>
  );
}