/**
 * api/axios.js
 *
 * Single Axios instance used by the whole app.
 *
 * - Request interceptor: attaches the access token as a Bearer header
 *   on every outgoing request (Tier 1 -> Tier 2 communication).
 * - Response interceptor: on a 401 (expired access token), calls
 *   /auth/token/refresh/ with the refresh token, retries the original
 *   request once with the new access token. If the refresh token is
 *   also invalid/expired, the user is logged out.
 *
 * Tokens are kept in memory (via tokenStore) rather than localStorage
 * for this demo - in a production deployment these would be httpOnly
 * cookies set by the server.
 */
import axios from "axios";

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || "http://127.0.0.1:8000/api/v1";

// Simple in-memory token store, shared with AuthContext.
export const tokenStore = {
  access: null,
  refresh: null,
};

export const setTokens = ({ access, refresh }) => {
  if (access !== undefined) tokenStore.access = access;
  if (refresh !== undefined) tokenStore.refresh = refresh;
};

export const clearTokens = () => {
  tokenStore.access = null;
  tokenStore.refresh = null;
};

const api = axios.create({
  baseURL: API_BASE_URL,
});

// Callback invoked when refresh fails entirely - AuthContext wires this
// up to perform a full logout + redirect.
let onAuthFailure = () => {};
export const registerAuthFailureHandler = (fn) => {
  onAuthFailure = fn;
};

api.interceptors.request.use((config) => {
  if (tokenStore.access) {
    config.headers.Authorization = `Bearer ${tokenStore.access}`;
  }
  return config;
});

let refreshPromise = null;

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const { response, config } = error;

    if (response && response.status === 401 && !config._retry && tokenStore.refresh) {
      config._retry = true;

      try {
        if (!refreshPromise) {
          refreshPromise = axios
            .post(`${API_BASE_URL}/auth/token/refresh/`, { refresh: tokenStore.refresh })
            .then((res) => {
              setTokens({ access: res.data.access, refresh: res.data.refresh || tokenStore.refresh });
              return res.data.access;
            })
            .finally(() => {
              refreshPromise = null;
            });
        }

        const newAccess = await refreshPromise;
        config.headers.Authorization = `Bearer ${newAccess}`;
        return api(config);
      } catch (refreshError) {
        clearTokens();
        onAuthFailure();
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default api;
