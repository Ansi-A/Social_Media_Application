import base64
import json
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests
import streamlit as st


BACKEND_BASE = "http://localhost:8000"  # backend API base


# -----------------------------
# Helpers
# -----------------------------

def _jwt_payload(token: str) -> Dict[str, Any]:
    """Decode JWT payload without verifying signature.

    Frontend in this repo also decodes JWT client-side to get user_id.
    """
    try:
        parts = token.split(".")
        if len(parts) < 2:
            return {}
        payload_b64 = parts[1]
        payload_b64 += "=" * (-len(payload_b64) % 4)  # pad
        decoded = base64.urlsafe_b64decode(payload_b64.encode("utf-8")).decode("utf-8")
        return json.loads(decoded)
    except Exception:
        return {}


def api_headers() -> Dict[str, str]:
    token = st.session_state.get("jwt", "")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def api_login(email: str, password: str) -> Dict[str, Any]:
    # FastAPI OAuth2PasswordRequestForm expects username + password (form-encoded)
    payload = {"username": email, "password": password}
    res = requests.post(f"{BACKEND_BASE}/login", data=payload, timeout=30)
    res.raise_for_status()
    return res.json()


def api_signup(email: str, password: str) -> None:
    res = requests.post(
        f"{BACKEND_BASE}/users/",
        json={"email": email, "password": password},
        timeout=30,
    )
    res.raise_for_status()


def api_get_posts(limit: int, search: str) -> List[Dict[str, Any]]:
    params = {"limit": str(limit), "skip": "0", "search": search}
    res = requests.get(f"{BACKEND_BASE}/posts/", params=params, headers={}, timeout=30)
    res.raise_for_status()
    return res.json()


def api_create_post(title: str, content: str, published: bool) -> Dict[str, Any]:
    res = requests.post(
        f"{BACKEND_BASE}/posts/",
        json={"title": title, "content": content, "published": published},
        headers=api_headers(),
        timeout=30,
    )
    res.raise_for_status()
    return res.json()


def api_delete_post(post_id: int) -> None:
    res = requests.delete(
        f"{BACKEND_BASE}/posts/{post_id}",
        headers=api_headers(),
        timeout=30,
    )
    if res.status_code not in (204,):
        # try to provide message
        try:
            res.raise_for_status()
        except Exception as e:
            raise e


def api_vote(post_id: int, dir_: int) -> None:
    res = requests.post(
        f"{BACKEND_BASE}/votes/",
        json={"post_id": post_id, "dir": dir_},
        headers=api_headers(),
        timeout=30,
    )
    res.raise_for_status()


# -----------------------------
# UI styling
# -----------------------------

st.set_page_config(
    page_title="Social App Dashboard",
    layout="wide",
)

st.markdown(
    """
    <style>
    :root{--bg:#0b1220;--card:rgba(18,27,47,.85);--text:#e8eefc;--muted:#a7b2d6;--brand:#7c5cff;--border:rgba(255,255,255,.08);--danger:#ff4d6d;}
    html, body { background: radial-gradient(900px 500px at 10% 0%, rgba(124,92,255,.25), transparent 60%), var(--bg) !important; }

    /* Streamlit text */
    .stApp { color: var(--text); }

    /* Nice containers */
    section[data-testid="stVerticalBlock"]{ border-radius:16px; }

    /* Buttons */
    button[kind="primary"], .stButton button{ border-radius: 12px; }
    .btn-primary{ background: var(--brand) !important; border-color: var(--brand) !important; }

    /* Typography */
    .muted{ color: var(--muted); }
    .post-title{ margin: 0 0 6px; font-weight: 800; font-size: 16px; }
    .post-content{ white-space: pre-wrap; color: rgba(232,238,252,.92); line-height:1.45; }

    /* Card wrapper for each post */
    .post-card{
        background: rgba(18,27,47,.78);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 14px 14px 10px;
    }

    .post-meta{ color: var(--muted); font-size: 12px; margin-top: 2px; }

    .badge{
        display:inline-flex; align-items:center; gap:8px;
        padding: 6px 10px;
        border-radius: 999px;
        border: 1px solid var(--border);
        background: rgba(0,0,0,.10);
        color: rgba(232,238,252,.92);
        font-size: 12px;
    }

    .badge-brand{ border-color: rgba(124,92,255,.35); background: rgba(124,92,255,.12); }
    .badge-danger{ border-color: rgba(255,77,109,.35); background: rgba(255,77,109,.12); }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# State init
# -----------------------------

if "jwt" not in st.session_state:
    st.session_state.jwt = ""

if "user_id" not in st.session_state:
    st.session_state.user_id = None


token = st.session_state.get("jwt", "")
if token and not st.session_state.get("user_id"):
    st.session_state.user_id = _jwt_payload(token).get("user_id")


# -----------------------------
# Top bar
# -----------------------------

col_brand, col_actions = st.columns([3, 2])
with col_brand:
    st.markdown("""<div style='font-size:20px;font-weight:800;letter-spacing:.2px;'>Social App</div>""", unsafe_allow_html=True)

with col_actions:
    if st.session_state.jwt:
        st.caption("Authenticated")
        if st.button("Logout", type="secondary", use_container_width=True):
            st.session_state.jwt = ""
            st.session_state.user_id = None
            st.rerun()
    else:
        st.caption("Not logged in")


# -----------------------------
# Auth pages
# -----------------------------

if not st.session_state.jwt:
    tab_login, tab_signup = st.tabs(["Login", "Sign up"])

    with tab_login:
        with st.container(border=True):
            st.markdown("#### Login")
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            if st.button("Login", type="primary"): 
                try:
                    data = api_login(email, password)
                    st.session_state.jwt = data.get("access_token", "")
                    st.session_state.user_id = _jwt_payload(st.session_state.jwt).get("user_id")
                    st.success("Logged in")
                    st.rerun()
                except requests.HTTPError as e:
                    msg = "Login failed"
                    try:
                        msg = e.response.json().get("detail", msg)
                    except Exception:
                        pass
                    st.error(msg)

    with tab_signup:
        with st.container(border=True):
            st.markdown("#### Create account")
            email = st.text_input("Email", key="signup_email")
            password = st.text_input("Password", type="password", key="signup_password")
            if st.button("Sign up", type="primary"): 
                try:
                    api_signup(email, password)
                    st.success("Signup successful. Please login.")
                    st.rerun()
                except requests.HTTPError as e:
                    msg = "Signup failed"
                    try:
                        msg = e.response.json().get("detail", msg)
                    except Exception:
                        pass
                    st.error(msg)

    st.stop()


# -----------------------------
# Dashboard
# -----------------------------

st.markdown("---")

left, right = st.columns([3, 2])
with left:
    st.markdown("### Posts")

    search = st.text_input("Search by title", value="")
    limit = st.slider("Limit", min_value=1, max_value=10, value=5, step=1)

    refresh = st.button("Refresh", type="secondary")

    if refresh or "posts_cache" not in st.session_state:
        try:
            st.session_state.posts_cache = api_get_posts(limit=limit, search=search)
        except requests.HTTPError as e:
            st.session_state.posts_cache = []
            st.error("Failed to load posts")
            try:
                st.error(e.response.json().get("detail"))
            except Exception:
                pass

    posts: List[Dict[str, Any]] = st.session_state.get("posts_cache", [])

    if not posts:
        st.caption("No posts found.")
    else:
        for item in posts:
            # Backend schema returns { Post: ..., votes: int }
            post = item.get("Post") or {}
            post_id = post.get("id")
            title = post.get("title", "")
            content = post.get("content", "")
            votes = item.get("votes", 0) or 0
            owner_id = post.get("owner_id")
            created_at = post.get("created_at")

            is_owner = st.session_state.user_id is not None and owner_id is not None and str(owner_id) == str(st.session_state.user_id)

            with st.container(border=False):
                st.markdown(
                    """
                    <div class='post-card'>
                        <div class='post-title'>{title}</div>
                        <div class='post-meta'>
                            <span class='badge badge-brand'>👍 {votes}</span>
                            <span style='margin-left:10px;' class='badge'>{created}</span>
                        </div>
                        <div class='post-content'>{content}</div>
                    </div>
                    """.format(
                        title=title.replace("'", "&#39;"),
                        votes=str(votes),
                        created=(str(created_at)[:19].replace("T", " ") if created_at else ""),
                        content=content.replace("'", "&#39;")
                    ),
                    unsafe_allow_html=True,
                )




            # Action buttons
            action_cols = st.columns([1, 1, 1, 1])

            with action_cols[0]:
                if st.button("👍 Upvote", key=f"up_{post_id}"):
                    try:
                        api_vote(int(post_id), 1)
                        st.success("Voted")
                        st.session_state.posts_cache = api_get_posts(limit=limit, search=search)
                        st.rerun()
                    except requests.HTTPError as e:
                        st.error(getattr(e.response, "text", "Vote failed"))

            with action_cols[1]:
                if st.button("👎 Downvote", key=f"down_{post_id}"):
                    try:
                        api_vote(int(post_id), 0)
                        st.success("Vote updated")
                        st.session_state.posts_cache = api_get_posts(limit=limit, search=search)
                        st.rerun()
                    except requests.HTTPError as e:
                        st.error(getattr(e.response, "text", "Vote failed"))

            with action_cols[2]:
                if is_owner:
                    if st.button("🗑️ Delete", key=f"del_{post_id}"):
                        api_delete_post(int(post_id))
                        st.toast("Post deleted", icon="✅")
                        st.session_state.posts_cache = api_get_posts(limit=limit, search=search)
                        st.rerun()
                else:
                    st.write("")

            with action_cols[3]:
                st.write("")



with right:
    st.markdown("### Create post")
    with st.container(border=True):
        with st.form("create_post_form", clear_on_submit=True):
            t_title = st.text_input("Title", max_chars=200)
            t_content = st.text_area("Content", height=180, max_chars=5000)
            t_published = st.checkbox("Published", value=True)
            submitted = st.form_submit_button("Create", use_container_width=True)

            if submitted:
                if not t_title.strip() or not t_content.strip():
                    st.error("Title and content are required")
                else:
                    try:
                        api_create_post(t_title.strip(), t_content, t_published)
                        st.success("Post created")
                        st.session_state.posts_cache = api_get_posts(limit=limit, search=search)
                        st.rerun()
                    except requests.HTTPError as e:
                        msg = "Could not create post"
                        try:
                            msg = e.response.json().get("detail", msg)
                        except Exception:
                            pass
                        st.error(msg)

