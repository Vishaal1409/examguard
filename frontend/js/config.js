/**
 * ExamGuard Lite — Client Configuration & Shared Constants
 * Provides relative API resolution, centralized auth token handling,
 * request interceptors, and error handling for production & development.
 */

const CONFIG = {
  // Default to relative API URLs (empty string) when frontend and backend share the host.
  // Can be overridden via window.EXAMGUARD_API_URL if hosted separately.
  API_BASE: (typeof window !== 'undefined' && window.EXAMGUARD_API_URL !== undefined)
    ? window.EXAMGUARD_API_URL
    : '',

  // Endpoint path mapping (relative)
  ENDPOINTS: {
    HEALTH: '/health',
    LOGIN: '/login',
    REGISTER: '/register',
    ANALYZE_TEXT: '/analyze-text',
    CAMERA_SESSIONS: '/camera-sessions',
    ANALYZE_VIDEO: '/analyze-video',
    SESSIONS: '/sessions',
    SESSION_DETAIL: (id) => `/sessions/${id}`,
    EVENT_REVIEW: (id) => `/events/${id}`,
    STATS: '/stats',
  },

  // Storage keys (browser-side)
  TOKEN_KEY: 'examguard_token',
  USER_KEY: 'examguard_user',
  DEMO_MODE_KEY: 'examguard_demo_mode',

  // Validation limits matching backend API contract
  LIMITS: {
    MAX_VIDEO_BYTES: 30 * 1024 * 1024, // 30 MB
    MAX_VIDEO_SECONDS: 60,             // 60 seconds
    MIN_TEXT_WORDS: 8,                 // Shorter answers are skipped in text analysis
    MAX_TEXT_SUBMISSIONS: 200,         // Max submissions per batch
    ALLOWED_EXTENSIONS: ['.mp4', '.webm', '.mov'],
    ALLOWED_MIME_TYPES: ['video/mp4', 'video/webm', 'video/quicktime']
  },

  // Behavior category definitions
  BEHAVIORS: {
    normal: {
      label: 'Normal Behaviour',
      color: 'emerald',
      hex: '#10b981',
      bgClass: 'bg-emerald-500',
      badgeClass: 'bg-emerald-100 text-emerald-800 border-emerald-300'
    },
    looking_sideways: {
      label: 'Looking Sideways',
      color: 'amber',
      hex: '#f59e0b',
      bgClass: 'bg-amber-500',
      badgeClass: 'bg-amber-100 text-amber-800 border-amber-300'
    },
    phone_use: {
      label: 'Phone Usage',
      color: 'rose',
      hex: '#ef4444',
      bgClass: 'bg-rose-500',
      badgeClass: 'bg-rose-100 text-rose-800 border-rose-300'
    },
    phone_detected: {
      label: 'Phone Detected',
      color: 'rose',
      hex: '#ef4444',
      bgClass: 'bg-rose-500',
      badgeClass: 'bg-rose-100 text-rose-800 border-rose-300'
    },
    multiple_people: {
      label: 'Multiple People',
      color: 'rose',
      hex: '#dc2626',
      bgClass: 'bg-rose-600',
      badgeClass: 'bg-rose-100 text-rose-800 border-rose-300'
    },
    cell_phone: {
      label: 'Cell Phone Detected',
      color: 'rose',
      hex: '#ef4444',
      bgClass: 'bg-rose-500',
      badgeClass: 'bg-rose-100 text-rose-800 border-rose-300'
    },
    multiple_persons: {
      label: 'Multiple Persons in Frame',
      color: 'rose',
      hex: '#dc2626',
      bgClass: 'bg-rose-600',
      badgeClass: 'bg-rose-100 text-rose-800 border-rose-300'
    }
  }
};

// Formatting helpers
function formatBytes(bytes, decimals = 1) {
  if (!bytes || bytes === 0) return '0 B';
  const k = 1024;
  const dm = decimals < 0 ? 0 : decimals;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}

function formatSeconds(seconds) {
  if (seconds === undefined || seconds === null || isNaN(seconds)) return '00:00';
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
}

// Auth state management helpers
function getAuthToken() {
  return localStorage.getItem(CONFIG.TOKEN_KEY) || sessionStorage.getItem(CONFIG.TOKEN_KEY);
}

function setAuthToken(token, remember = true) {
  if (token) {
    if (remember) {
      localStorage.setItem(CONFIG.TOKEN_KEY, token);
    } else {
      sessionStorage.setItem(CONFIG.TOKEN_KEY, token);
    }
  } else {
    localStorage.removeItem(CONFIG.TOKEN_KEY);
    sessionStorage.removeItem(CONFIG.TOKEN_KEY);
  }
}

function getCurrentUser() {
  const userJson = localStorage.getItem(CONFIG.USER_KEY) || sessionStorage.getItem(CONFIG.USER_KEY);
  if (!userJson) return null;
  try {
    return JSON.parse(userJson);
  } catch {
    return null;
  }
}

function setCurrentUser(user, remember = true) {
  if (user) {
    const serialized = JSON.stringify(user);
    if (remember) {
      localStorage.setItem(CONFIG.USER_KEY, serialized);
    } else {
      sessionStorage.setItem(CONFIG.USER_KEY, serialized);
    }
  } else {
    localStorage.removeItem(CONFIG.USER_KEY);
    sessionStorage.removeItem(CONFIG.USER_KEY);
  }
}

function clearAuth() {
  localStorage.removeItem(CONFIG.TOKEN_KEY);
  localStorage.removeItem(CONFIG.USER_KEY);
  sessionStorage.removeItem(CONFIG.TOKEN_KEY);
  sessionStorage.removeItem(CONFIG.USER_KEY);
}

// Demo mode: default is FALSE (real backend mode is standard)
function isDemoMode() {
  const item = localStorage.getItem(CONFIG.DEMO_MODE_KEY);
  return item === 'true'; // Default is false unless explicitly checked
}

function setDemoMode(enabled) {
  localStorage.setItem(CONFIG.DEMO_MODE_KEY, enabled ? 'true' : 'false');
}

/**
 * Robust API Fetch Wrapper
 * - Attaches relative or base URL
 * - Automatically attaches Authorization: Bearer <token>
 * - Intercepts 401 unauthorized & expired tokens
 * - Produces clear human-readable error messages when backend is offline
 */
async function apiFetch(endpoint, options = {}) {
  const url = `${CONFIG.API_BASE}${endpoint}`;
  const headers = Object.assign({}, options.headers || {});

  // Attach token if available and not explicitly disabled
  const token = getAuthToken();
  if (token && options.auth !== false && !headers['Authorization']) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  // Set default JSON Content-Type if body is string/object (and not FormData)
  if (options.body && !(options.body instanceof FormData) && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }

  try {
    const response = await fetch(url, {
      ...options,
      headers
    });

    // Handle token expiry or unauthorized access
    if (response.status === 401) {
      const isAuthEndpoint = endpoint === '/login' || endpoint === '/register';
      if (!isAuthEndpoint) {
        clearAuth();
        const currentPath = window.location.pathname;
        if (!currentPath.includes('login.html') && !currentPath.includes('register.html') && !currentPath.includes('index.html')) {
          window.location.href = `login.html?expired=1&redirect=${encodeURIComponent(currentPath)}`;
        }
      }
    }

    return response;
  } catch (err) {
    if (err && err.name === 'AbortError') {
      throw err;
    }
    // Network failure / Server offline
    console.error(`API Error calling ${endpoint}:`, err);
    throw new Error('ExamGuard backend service is unavailable. Please ensure the backend server is running.');
  }
}
