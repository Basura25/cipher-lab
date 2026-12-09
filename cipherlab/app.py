import streamlit as st
from cryptography.exceptions import InvalidTag

from cipherlab import caesar, b64_encode, b64_decode, sha256_hash, aes_encrypt, aes_decrypt

st.set_page_config(page_title="CipherLab", page_icon="🔐", layout="centered")

# ------------------------------------------------------------------
# Colourful theme (CSS)
# ------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root{
  --amber:#ffb020; --sky:#38bdf8; --mint:#34d399; --pink:#f472b6; --violet:#a78bfa;
  --bg:#0b1020; --card:rgba(255,255,255,.05); --line:rgba(255,255,255,.12); --text:#eef2ff; --mute:#a5b0d0;
}

/* Page background with soft colour glows */
.stApp{
  background:
    radial-gradient(600px 400px at 10% 0%, rgba(56,189,248,.18), transparent 60%),
    radial-gradient(500px 400px at 95% 10%, rgba(244,114,182,.18), transparent 60%),
    radial-gradient(600px 500px at 50% 100%, rgba(52,211,153,.14), transparent 60%),
    var(--bg);
  color:var(--text);
  font-family:'Space Grotesk',sans-serif;
}
[data-testid="stHeader"]{background:transparent}
h1,h2,h3,p,label,li,input,textarea,button{font-family:'Space Grotesk',sans-serif}

/* Hero banner */
.hero{
  position:relative; overflow:hidden; border-radius:24px; padding:34px 30px 28px; margin-bottom:22px;
  background:linear-gradient(120deg,#0ea5e9 0%,#22c55e 35%,#f59e0b 65%,#ec4899 100%);
  box-shadow:0 20px 50px -20px rgba(236,72,153,.55);
}
.hero::after{
  content:""; position:absolute; inset:0;
  background:repeating-linear-gradient(90deg,rgba(255,255,255,.07) 0 1px,transparent 1px 28px),
             repeating-linear-gradient(0deg,rgba(255,255,255,.07) 0 1px,transparent 1px 28px);
}
.hero *{position:relative; z-index:1}
.hero h1{margin:0; font-size:46px; line-height:1; color:#0b1020 !important; font-weight:700; letter-spacing:-.5px}
.hero p{margin:10px 0 16px; color:#0b1020; font-size:17px; max-width:520px}
.chips{display:flex; flex-wrap:wrap; gap:8px}
.chip{background:rgba(11,16,32,.85); color:#fff; padding:6px 14px; border-radius:999px; font-size:14px; font-weight:600}

/* Tabs as colourful pills */
.stTabs [role="tablist"]{gap:8px; flex-wrap:wrap; border-bottom:none !important; box-shadow:none !important; padding-bottom:4px}
.stTabs [role="tab"]{
  background:var(--card); border:1px solid var(--line) !important; border-radius:999px;
  padding:8px 18px !important; height:auto; color:var(--mute); font-weight:600;
}
.stTabs [role="tab"] p{font-size:15px; font-weight:600}
.stTabs [role="tab"]::after, .stTabs [role="tab"]::before, .stTabs [role="tablist"]::after, .stTabs [role="tablist"]::before{display:none !important}
.stTabs [role="tab"] *{border-bottom:none !important; box-shadow:none !important}
.stTabs .react-aria-SelectionIndicator{display:none !important}
.stTabs [role="tab"]:nth-child(1)[aria-selected="true"]{background:var(--amber); border-color:var(--amber) !important}
.stTabs [role="tab"]:nth-child(2)[aria-selected="true"]{background:var(--sky);   border-color:var(--sky) !important}
.stTabs [role="tab"]:nth-child(3)[aria-selected="true"]{background:var(--mint);  border-color:var(--mint) !important}
.stTabs [role="tab"]:nth-child(4)[aria-selected="true"]{background:var(--pink);  border-color:var(--pink) !important}
.stTabs [role="tab"][aria-selected="true"] p{color:#0b1020 !important}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{display:none}

/* Glass cards for each tool */
.st-key-caesar_card, .st-key-b64_card, .st-key-aes_card, .st-key-hash_card{
  background:var(--card); border:1px solid var(--line); border-radius:20px;
  padding:22px 22px 10px; backdrop-filter:blur(6px); margin-top:8px;
}
.st-key-caesar_card{border-top:4px solid var(--amber)}
.st-key-b64_card{border-top:4px solid var(--sky)}
.st-key-aes_card{border-top:4px solid var(--mint)}
.st-key-hash_card{border-top:4px solid var(--pink)}

/* Card titles */
.tool-title{display:flex; align-items:center; gap:12px; margin:0 0 6px}
.tool-title .icon{width:44px; height:44px; border-radius:14px; display:grid; place-items:center; font-size:22px}
.tool-title h3{margin:0; font-size:24px; color:var(--text)}
.tool-title small{display:block; color:var(--mute); font-size:14px; font-weight:400}

/* Inputs */
.stTextArea textarea, .stTextInput input{
  background:rgba(0,0,0,.35) !important; color:var(--text) !important;
  border:1px solid var(--line) !important; border-radius:14px !important; font-size:16px !important;
}
.stTextArea textarea:focus, .stTextInput input:focus{border-color:var(--violet) !important; box-shadow:0 0 0 3px rgba(167,139,250,.3) !important}
label p{color:var(--mute) !important; font-weight:600 !important}

/* Buttons: colour follows each card */
.stButton > button{
  border:none; border-radius:14px; padding:10px 0; font-weight:700; font-size:16px;
  transition:transform .15s ease, box-shadow .15s ease;
}
.stButton > button:hover{transform:translateY(-2px)}
.st-key-caesar_card .stButton > button{background:linear-gradient(135deg,#ffcf5c,#ff8a00); color:#1a1200; box-shadow:0 8px 20px -8px #ff8a00}
.st-key-b64_card   .stButton > button{background:linear-gradient(135deg,#7dd3fc,#2563eb); color:#03101f; box-shadow:0 8px 20px -8px #2563eb}
.st-key-aes_card   .stButton > button{background:linear-gradient(135deg,#6ee7b7,#059669); color:#02170c; box-shadow:0 8px 20px -8px #059669}
.st-key-hash_card  .stButton > button{background:linear-gradient(135deg,#f9a8d4,#db2777); color:#22030f; box-shadow:0 8px 20px -8px #db2777}

/* Results */
[data-testid="stCode"] pre, .stCode pre{
  background:rgba(0,0,0,.45) !important; border:1px dashed var(--line); border-radius:14px;
}
[data-testid="stCode"] code, .stCode code{font-family:'JetBrains Mono',monospace !important; color:#fde68a !important; white-space:pre-wrap !important; word-break:break-all}

/* Expanders and alerts */
[data-testid="stExpander"] details{background:rgba(0,0,0,.25); border:1px solid var(--line); border-radius:14px}
[data-testid="stAlert"]{border-radius:14px}

/* Footer */
.foot{text-align:center; color:var(--mute); font-size:14px; margin-top:26px}
.foot b{background:linear-gradient(90deg,var(--sky),var(--mint),var(--amber),var(--pink)); -webkit-background-clip:text; background-clip:text; color:transparent}
</style>
""",
    unsafe_allow_html=True,
)


def tool_title(icon, title, subtitle, colour):
    st.markdown(
        f"""<div class="tool-title">
              <div class="icon" style="background:{colour}22;border:1px solid {colour}">{icon}</div>
              <h3>{title}<small>{subtitle}</small></h3>
            </div>""",
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------
# Hero
# ------------------------------------------------------------------
st.markdown(
    """
<div class="hero">
  <h1>🔐 CipherLab</h1>
  <p>Encrypt, decrypt and hash text right on your computer — and see how each method really works.</p>
  <div class="chips">
    <span class="chip">🏛️ Caesar</span><span class="chip">🔤 Base64</span>
    <span class="chip">🛡️ AES-256</span><span class="chip">🧬 SHA-256</span>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

caesar_tab, b64_tab, aes_tab, hash_tab = st.tabs(["🏛️ Caesar", "🔤 Base64", "🛡️ AES-256", "🧬 SHA-256"])

# ---------- Caesar ----------
with caesar_tab:
    with st.container(key="caesar_card"):
        tool_title("🏛️", "Caesar cipher", "Shift every letter along the alphabet", "#ffb020")
        text = st.text_area("Text", key="c_text", placeholder="Type a message, e.g. HELLO")
        shift = st.slider("Key (shift)", 1, 25, 3)
        col1, col2 = st.columns(2)
        if col1.button("🔒 Encrypt", key="c_enc", width="stretch"):
            st.code(caesar(text, shift), language=None)
        if col2.button("🔓 Decrypt", key="c_dec", width="stretch"):
            st.code(caesar(text, -shift), language=None)

        with st.expander("🕵️ Brute-force attack: try all 25 keys"):
            if text:
                rows = [{"Key": k, "Result": caesar(text, -k)} for k in range(1, 26)]
                st.dataframe(rows, hide_index=True, width="stretch")
            else:
                st.write("Type some encrypted text above to see every possible key.")

        st.info("Only 25 possible keys, so a computer cracks it instantly. Never use it for real secrets.")

# ---------- Base64 ----------
with b64_tab:
    with st.container(key="b64_card"):
        tool_title("🔤", "Base64", "Turn any text into safe, copyable characters", "#38bdf8")
        text = st.text_area("Text", key="b_text", placeholder="Type text, or paste Base64 to decode")
        col1, col2 = st.columns(2)
        if col1.button("➡️ Encode", key="b_enc", width="stretch"):
            st.code(b64_encode(text), language=None)
        if col2.button("⬅️ Decode", key="b_dec", width="stretch"):
            try:
                st.code(b64_decode(text.strip()), language=None)
            except ValueError:
                st.error("That is not valid Base64 text.")
        st.warning("Base64 is encoding, not encryption: there is no key and anyone can decode it.")

# ---------- AES ----------
with aes_tab:
    with st.container(key="aes_card"):
        tool_title("🛡️", "AES-256-GCM", "Real encryption, protected by your password", "#34d399")
        text = st.text_area("Text or encrypted token", key="a_text", placeholder="Your secret message")
        password = st.text_input("Password", type="password", key="a_pw", placeholder="At least 8 characters")
        col1, col2 = st.columns(2)
        if col1.button("🔒 Encrypt", key="a_enc", width="stretch"):
            if len(password) < 8:
                st.error("Use a password with at least 8 characters.")
            else:
                with st.spinner("Deriving key (600,000 PBKDF2 rounds)…"):
                    st.code(aes_encrypt(text, password), language=None)
        if col2.button("🔓 Decrypt", key="a_dec", width="stretch"):
            try:
                with st.spinner("Decrypting…"):
                    st.success(aes_decrypt(text.strip(), password))
            except (InvalidTag, ValueError):
                st.error("Wrong password, or the encrypted text was changed.")

        with st.expander("⚙️ How it works"):
            st.markdown(
                "- Your password goes through **PBKDF2-SHA256** (600,000 rounds) with a random **salt** to make a 256-bit key.\n"
                "- A random **nonce** means the same text encrypts differently every time.\n"
                "- **GCM** adds a tag, so any change to the token is detected.\n"
                "- Output = Base64( salt 16 B + nonce 12 B + ciphertext + tag )."
            )

# ---------- SHA-256 ----------
with hash_tab:
    with st.container(key="hash_card"):
        tool_title("🧬", "SHA-256", "A one-way fingerprint of your text", "#f472b6")
        text = st.text_area("Text", key="h_text", placeholder="Type anything and watch the hash change")
        if text:
            st.code(sha256_hash(text), language=None)
        given = st.text_input("Compare with a hash (optional)", key="h_cmp", placeholder="Paste a SHA-256 hash")
        if given and text:
            if sha256_hash(text) == given.strip().lower():
                st.success("✅ Match — the text is unchanged.")
            else:
                st.error("❌ No match — the text is different or was modified.")
        st.info("Hashing is one-way. For storing passwords, real systems use slow salted hashes like bcrypt or Argon2.")

st.markdown(
    '<p class="foot">Everything runs locally on your computer · Built with <b>Python, cryptography & Streamlit</b></p>',
    unsafe_allow_html=True,
)