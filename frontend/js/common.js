const API_BASE = "http://localhost:8000/api"; // 本番環境ではドメインに変更

// ===== API Helper =====
async function api(path, options = {}) {
  const token = localStorage.getItem("token");
  const headers = { "Content-Type": "application/json", ...options.headers };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "エラーが発生しました" }));
    throw new Error(err.detail || "エラーが発生しました");
  }
  return res.json();
}

// ===== Auth =====
function getUser() {
  try { return JSON.parse(localStorage.getItem("user") || "null"); } 
  catch { return null; }
}

function logout() {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
  window.location.href = "/pages/login.html";
}

function requireAuth() {
  if (!localStorage.getItem("token")) {
    window.location.href = "/pages/login.html";
    return false;
  }
  return true;
}

// ===== Header =====
function renderHeader() {
  const user = getUser();
  const header = document.getElementById("header");
  if (!header) return;

  header.innerHTML = `
    <a href="/index.html" class="logo">NEXUS SHOP</a>
    <nav>
      <div class="nav-links" style="display:flex;gap:1.5rem;align-items:center">
        <a href="/index.html">商品一覧</a>
        ${user 
          ? `<span style="color:var(--text-muted);font-size:0.85rem">${user.name}</span>
             <a href="#" onclick="logout()" style="color:var(--text-muted);font-size:0.85rem">ログアウト</a>`
          : `<a href="/pages/login.html">ログイン</a>
             <a href="/pages/register.html" style="color:var(--accent2)">登録</a>`
        }
      </div>
      <button class="cart-btn" onclick="location.href='/pages/cart.html'">
        🛒 カート
        <span class="cart-badge" id="cart-count" style="display:none">0</span>
      </button>
    </nav>
  `;
  updateCartBadge();
}

async function updateCartBadge() {
  if (!localStorage.getItem("token")) return;
  try {
    const items = await api("/cart/");
    const total = items.reduce((sum, i) => sum + i.quantity, 0);
    const badge = document.getElementById("cart-count");
    if (badge) {
      badge.textContent = total;
      badge.style.display = total > 0 ? "flex" : "none";
    }
  } catch {}
}

// ===== Toast =====
function showToast(message, type = "info") {
  const existing = document.querySelector(".toast");
  if (existing) existing.remove();
  const toast = document.createElement("div");
  toast.className = `toast ${type}`;
  toast.textContent = message;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}

// ===== Format =====
function formatPrice(price) {
  return "¥" + Number(price).toLocaleString("ja-JP");
}
