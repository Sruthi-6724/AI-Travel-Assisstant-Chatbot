CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&family=Figtree:wght@400;500;600&display=swap');
:root{--ink:#2B2D6E;--lagoon:#00A6A6;--hibiscus:#E63E6D;--marigold:#FFB627;--mist:#F5F3FF;}
html, body, .stApp, .stMarkdown, p, li, label, button, textarea {font-family:'Figtree',sans-serif;}
.stApp{background:var(--mist);color:var(--ink);}
header[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2rem;max-width:760px;}

/* hero */
.hero{position:relative;overflow:hidden;background:var(--ink);border-radius:28px 28px 28px 6px;
      padding:2.2rem 2rem 2.4rem;margin-bottom:1.4rem;}
.hero-title{position:relative;z-index:1;font-family:'Bricolage Grotesque',sans-serif;font-weight:800;
            font-size:3.4rem;line-height:1;color:#fff;}
.hero-sub{position:relative;z-index:1;max-width:25rem;margin-top:.7rem;font-size:1.05rem;color:#E4E2FF;}
.sun{position:absolute;right:-35px;top:-35px;width:160px;height:160px;border-radius:50%;background:var(--marigold);}
.sea{position:absolute;right:70px;bottom:-55px;width:130px;height:130px;border-radius:50%;background:var(--lagoon);}
.bloom{position:absolute;right:-22px;bottom:24px;width:76px;height:76px;border-radius:50%;background:var(--hibiscus);}

/* buttons */
.stButton > button{border:2px solid var(--ink);border-radius:999px;background:#fff;color:var(--ink);
                   font-weight:600;padding:.45rem 1rem;transition:transform .12s, background .12s;}
.stButton > button:hover{transform:translateY(-2px);color:var(--ink);border-color:var(--ink);}
[data-testid="column"]:nth-child(1) .stButton > button:hover,
[data-testid="stColumn"]:nth-child(1) .stButton > button:hover{background:var(--lagoon);color:#fff;}
[data-testid="column"]:nth-child(2) .stButton > button:hover,
[data-testid="stColumn"]:nth-child(2) .stButton > button:hover{background:var(--hibiscus);color:#fff;}
[data-testid="column"]:nth-child(3) .stButton > button:hover,
[data-testid="stColumn"]:nth-child(3) .stButton > button:hover{background:var(--marigold);}

/* chat bubbles (markers are added in Python, so this works across Streamlit versions) */
[data-testid="stChatMessage"]{border-radius:20px;padding:1rem 1.1rem;margin-bottom:.8rem;background:#fff;
                              border:2px solid var(--ink);}
[data-testid="stChatMessage"]:has(.a-marker){border-left:10px solid var(--marigold);}
[data-testid="stChatMessage"]:has(.u-marker){background:var(--ink);border-color:var(--ink);
                                             border-radius:20px 20px 6px 20px;}
[data-testid="stChatMessage"]:has(.u-marker) p{color:#fff;}
.a-marker,.u-marker{display:none;}

/* passport stamps: one per tool the agent used */
.stamp{display:inline-block;margin:.5rem .6rem 0 0;padding:3px 12px;border:2px dashed;border-radius:8px;
       font-weight:600;font-size:.82rem;transform:rotate(-2deg);background:#fff;}
.stamp.teal{color:var(--lagoon);border-color:var(--lagoon);}
.stamp.pink{color:var(--hibiscus);border-color:var(--hibiscus);}
.stamp.gold{color:#B07A00;border-color:var(--marigold);}
.stamp.ink{color:var(--ink);border-color:var(--ink);}

/* chat input */
[data-testid="stChatInput"]{border:2px solid var(--ink);border-radius:24px;}

/* sidebar */
[data-testid="stSidebar"]{background:var(--ink);}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] h3{color:#fff;}
[data-testid="stSidebar"] .stButton > button{background:var(--marigold);border-color:var(--marigold);color:var(--ink);}
</style>
"""