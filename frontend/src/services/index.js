import api from "./api";

const data = (p) => p.then((r) => r.data);

export const authService = {
  login: (email, password) => data(api.post("/api/auth/login", { email, password })),
  quickStart: (payload) => data(api.post("/api/auth/quick-start", payload)),
  register: (payload) => data(api.post("/api/auth/register", payload)),
  me: () => data(api.get("/api/users/me")),
  updateMe: (payload) => data(api.put("/api/users/me", payload)),
};

export const businessService = {
  list: (params) => data(api.get("/api/businesses", { params })),
  get: (id) => data(api.get(`/api/businesses/${id}`)),
  mine: () => data(api.get("/api/businesses/me")),
  updateMine: (payload) => data(api.put("/api/businesses/me", payload)),
  createMine: (payload) => data(api.post("/api/businesses/me", payload)),
  filters: () => data(api.get("/api/businesses/meta/filters")),
};

export const opportunityService = {
  list: (params) => data(api.get("/api/opportunities", { params })),
  get: (id) => data(api.get(`/api/opportunities/${id}`)),
  dashboard: () => data(api.get("/api/dashboard")),
  saved: () => data(api.get("/api/saved")),
  save: (business_id, notes = "") => data(api.post("/api/saved", { business_id, notes })),
  unsave: (business_id) => api.delete(`/api/saved/${business_id}`),
};

export const inquiryService = {
  list: (params) => data(api.get("/api/inquiries", { params })),
  create: (payload) => data(api.post("/api/inquiries", payload)),
  setStatus: (id, status, response_note = "") => data(api.patch(`/api/inquiries/${id}/status`, { status, response_note })),
};

export const adminService = {
  stats: () => data(api.get("/api/admin/stats")),
  analytics: () => data(api.get("/api/admin/analytics")),
  businesses: (params) => data(api.get("/api/admin/businesses", { params })),
  create: (payload) => data(api.post("/api/admin/businesses", payload)),
  update: (id, payload) => data(api.put(`/api/admin/businesses/${id}`, payload)),
  remove: (id) => api.delete(`/api/admin/businesses/${id}`),
  upload: (file) => {
    const form = new FormData();
    form.append("file", file);
    return data(api.post("/api/admin/businesses/upload", form, { headers: { "Content-Type": "multipart/form-data" } }));
  },
};

export const intelService = {
  search: (q, limit = 30) => data(api.get("/api/search", { params: { q, limit } })),
  similar: (id, limit = 5) => data(api.get(`/api/search/similar/${id}`, { params: { limit } })),
  chains: (params) => data(api.get("/api/chains/me", { params })),
  network: () => data(api.get("/api/chains/network")),
};