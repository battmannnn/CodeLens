import ast
import gc
import html
import json
import subprocess
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st
import streamlit.components.v1 as components

from backend.ingestion.github_loader import clone_github_repository
from backend.ingestion.indexer import index_repository
from backend.rag.rag_pipeline import RAGPipeline


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="CodeLens V3 | AI Code Intelligence",
    page_icon="⌘",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# THEME
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #070b14;
        --panel: #0c1422;
        --panel2: #101b2c;
        --line: rgba(89, 135, 180, .24);
        --cyan: #20e6e0;
        --purple: #b45cff;
        --muted: #91a4bb;
        --text: #e8f1fb;
    }

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp {
        background:
          radial-gradient(ellipse at 50% -20%, rgba(31, 108, 160, .22), transparent 45%),
          radial-gradient(ellipse at 95% 70%, rgba(143, 58, 210, .10), transparent 32%),
          var(--bg);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(7,11,20,.88); }
    [data-testid="stToolbar"] { right: 1rem; }
    .main .block-container { max-width: 1800px; padding: 1.1rem 1.5rem 2.8rem; }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a1220 0%, #080d17 100%);
        border-right: 1px solid var(--line);
    }
    section[data-testid="stSidebar"] > div { padding-top: 1.2rem; }
    h1, h2, h3, h4 { color: #f4f8ff !important; letter-spacing: -.035em; }
    p, label, span { color: inherit; }
    .brand {
        font-size: 1.55rem; font-weight: 800; letter-spacing: -.06em;
        background: linear-gradient(90deg, #f7fbff, var(--cyan), var(--purple));
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .eyebrow {
        color: var(--cyan); text-transform: uppercase; letter-spacing: .18em;
        font: 500 .68rem 'DM Mono', monospace;
    }
    .hero-title { font-size: 1.9rem; font-weight: 800; margin: 0; }
    .muted { color: var(--muted); font-size: .84rem; }
    .panel {
        background: linear-gradient(145deg, rgba(16,29,47,.96), rgba(9,17,30,.96));
        border: 1px solid var(--line); border-radius: 15px;
        padding: 1rem 1.05rem; box-shadow: 0 10px 35px rgba(0,0,0,.16);
    }
    .panel-title {
        color: #edf6ff; font-weight: 700; font-size: .98rem;
        margin-bottom: .25rem;
    }
    .metric-card {
        background: linear-gradient(145deg, rgba(16,34,52,.98), rgba(10,19,33,.98));
        border: 1px solid rgba(32,230,224,.24); border-radius: 13px;
        padding: .85rem 1rem; min-height: 94px;
    }
    .metric-value { font-size: 1.55rem; font-weight: 800; color: #f5fbff; }
    .metric-label { font-size: .75rem; color: #9db1c8; }
    .metric-icon { color: var(--cyan); font-size: 1.1rem; }
    .status-pill {
        display: inline-block; border: 1px solid rgba(32,230,224,.35);
        color: var(--cyan); border-radius: 99px; padding: .24rem .62rem;
        font: 500 .7rem 'DM Mono', monospace; background: rgba(32,230,224,.07);
    }
    .stButton > button, .stDownloadButton > button {
        border-radius: 9px; border: 1px solid rgba(32,230,224,.35);
        background: linear-gradient(100deg, rgba(17,104,127,.30), rgba(106,52,157,.25));
        color: #eafaff; font-weight: 650; transition: all .18s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        border-color: var(--cyan); box-shadow: 0 0 18px rgba(32,230,224,.18);
        color: white;
    }
    .stTextInput input, .stTextArea textarea, [data-baseweb="select"] > div {
        background: #0b1524 !important; color: #e8f1fb !important;
        border-color: rgba(89,135,180,.35) !important; border-radius: 9px !important;
    }
    div[data-testid="stMetric"] {
        background: #0d1929; border: 1px solid var(--line);
        border-radius: 12px; padding: .75rem;
    }
    div[data-testid="stMetricLabel"] { color: #9db1c8; }
    div[data-testid="stMetricValue"] { color: #f5fbff; }
    div[data-testid="stTabs"] button {
        color: #9db1c8; font-weight: 650;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: var(--cyan); border-bottom-color: var(--cyan);
    }
    div[data-testid="stChatMessage"] {
        background: rgba(14,26,43,.82); border: 1px solid var(--line);
        border-radius: 12px;
    }
    div[data-testid="stAlert"] { border-radius: 10px; }
    hr { border-color: var(--line); }
    /* Consistent dark inline-code badges across Streamlit Markdown and chat */
    code, pre, kbd, samp { font-family: 'DM Mono', monospace !important; }

    [data-testid="stMarkdownContainer"] code,
    [data-testid="stChatMessage"] code,
    .cl-chat-content code,
    code:not(pre code) {
        background: #1b3046 !important;
        color: #65eee8 !important;
        -webkit-text-fill-color: #65eee8 !important;
        border: 1px solid rgba(32,230,224,.24) !important;
        border-radius: 6px !important;
        padding: .14em .42em !important;
        font-size: .88em !important;
        font-weight: 500 !important;
        box-shadow: none !important;
    }

    [data-testid="stMarkdownContainer"] pre,
    [data-testid="stChatMessage"] pre,
    pre {
        background: #091321 !important;
        color: #dceafa !important;
        border: 1px solid rgba(89,135,180,.25) !important;
        border-radius: 9px !important;
    }

    [data-testid="stMarkdownContainer"] pre code,
    [data-testid="stChatMessage"] pre code,
    pre code {
        background: transparent !important;
        color: #dceafa !important;
        -webkit-text-fill-color: #dceafa !important;
        border: 0 !important;
        padding: 0 !important;
        box-shadow: none !important;
    }

    .stCaption, [data-testid="stCaptionContainer"] { color: var(--muted) !important; }

    /* FORCE READABLE TEXT IN STREAMLIT CONTROLS */
    .stButton > button,
    .stButton > button *,
    .stFormSubmitButton > button,
    .stFormSubmitButton > button * {
        color: #f4f9ff !important;
        -webkit-text-fill-color: #f4f9ff !important;
        opacity: 1 !important;
        text-shadow: none !important;
    }
    .stButton > button:disabled,
    .stButton > button:disabled * {
        color: #b8c9d9 !important;
        -webkit-text-fill-color: #b8c9d9 !important;
        opacity: .82 !important;
    }
    .stTextInput input, .stTextArea textarea {
        color: #f4f9ff !important;
        -webkit-text-fill-color: #f4f9ff !important;
        caret-color: #20e6e0 !important;
    }
    .stTextInput input::placeholder, .stTextArea textarea::placeholder {
        color: #9db1c8 !important;
        -webkit-text-fill-color: #9db1c8 !important;
        opacity: 1 !important;
    }
    [data-testid="stMarkdownContainer"],
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stMarkdownContainer"] strong,
    [data-testid="stMarkdownContainer"] em {
        color: #e8f1fb !important;
        opacity: 1 !important;
    }
    div[data-testid="stChatMessage"],
    div[data-testid="stChatMessage"] * {
        color: #e8f1fb !important;
        -webkit-text-fill-color: #e8f1fb !important;
        opacity: 1 !important;
    }
    .cl-chat-card {
        background: #101b2c !important;
        border: 1px solid rgba(32,230,224,.28) !important;
        border-radius: 13px !important;
        padding: 14px 16px !important;
        margin: 10px 0 !important;
        color: #f1f7ff !important;
        box-shadow: 0 8px 24px rgba(0,0,0,.16);
    }
    .cl-chat-role {
        color: #20e6e0 !important;
        font: 600 11px 'DM Mono', monospace !important;
        letter-spacing: .12em;
        margin-bottom: 8px;
    }
    .cl-chat-content {
        color: #f1f7ff !important;
        -webkit-text-fill-color: #f1f7ff !important;
        font-size: 14px !important;
        line-height: 1.65 !important;
        white-space: pre-wrap !important;
        overflow-wrap: anywhere !important;
        opacity: 1 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE + CACHED PIPELINE
# ============================================================

@st.cache_resource
def load_pipeline():
    return RAGPipeline()


DEFAULTS = {
    "messages": [],
    "repo_id": None,
    "repo_path": None,
    "repo_url": None,
    "indexed_chunks": 0,
    "selected_file": None,
    "active_view": "Architecture Graph",
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ============================================================
# REPOSITORY HELPERS
# ============================================================

SKIP_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules",
    ".qdrant", ".pytest_cache", "dist", "build", ".next",
}
SOURCE_EXTENSIONS = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".c", ".h",
    ".cpp", ".hpp", ".go", ".rs", ".php", ".rb", ".swift",
    ".kt", ".sql", ".html", ".css", ".json", ".yaml", ".yml",
    ".toml", ".md", ".sh",
}


def valid_github_url(url: str) -> bool:
    try:
        parsed = urlparse(url.strip())
        parts = parsed.path.strip("/").split("/")
        return (
            parsed.scheme in {"http", "https"}
            and parsed.netloc.lower() in {"github.com", "www.github.com"}
            and len(parts) >= 2
            and all(parts[:2])
        )
    except Exception:
        return False


def scan_repository(repo_path: str, max_files: int = 260):
    """Build a real file/folder inventory and Python import relationships."""
    root = Path(repo_path).resolve()
    files = []
    folders = {""}
    for path in root.rglob("*"):
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if any(part in SKIP_DIRS for part in relative.parts):
            continue
        if path.is_dir():
            folders.add(relative.as_posix())
        elif path.is_file() and path.suffix.lower() in SOURCE_EXTENSIONS:
            files.append(relative.as_posix())

    files.sort()
    files = files[:max_files]
    visible_dirs = set()
    for item in files:
        parent = Path(item).parent
        while str(parent) not in {"", "."}:
            visible_dirs.add(parent.as_posix())
            parent = parent.parent

    # Keep graph readable: folders + a bounded set of source files.
    nodes = [{"id": "root", "label": root.name, "kind": "root", "path": ""}]
    id_by_path = {"": "root"}
    for folder in sorted(visible_dirs, key=lambda x: (x.count("/"), x)):
        node_id = f"d:{folder}"
        id_by_path[folder] = node_id
        nodes.append({
            "id": node_id, "label": Path(folder).name,
            "kind": "folder", "path": folder,
        })
    for file_path in files:
        node_id = f"f:{file_path}"
        id_by_path[file_path] = node_id
        nodes.append({
            "id": node_id, "label": Path(file_path).name,
            "kind": "file", "path": file_path,
        })

    edges = []
    for path, node_id in list(id_by_path.items()):
        if not path:
            continue
        parent = Path(path).parent.as_posix()
        parent_id = id_by_path.get("" if parent == "." else parent)
        if parent_id:
            edges.append({"source": parent_id, "target": node_id, "kind": "contains"})

    # Resolve Python imports conservatively; only connect files found in this repo.
    module_map = {}
    for file_path in files:
        if file_path.endswith(".py"):
            module = file_path[:-3].replace("/", ".")
            if module.endswith(".__init__"):
                module = module[:-9]
            module_map[module] = file_path
            module_map[module.split(".")[-1]] = file_path

    for file_path in files:
        if not file_path.endswith(".py"):
            continue
        full_path = root / file_path
        try:
            source = full_path.read_text(encoding="utf-8", errors="replace")
            tree = ast.parse(source)
        except (OSError, SyntaxError, UnicodeError):
            continue
        imported = set()
        for item in ast.walk(tree):
            if isinstance(item, ast.Import):
                imported.update(alias.name for alias in item.names)
            elif isinstance(item, ast.ImportFrom) and item.module:
                imported.add(item.module)
        for module in imported:
            target = module_map.get(module)
            if not target:
                target = module_map.get(module.split(".")[-1])
            if target and target != file_path:
                edges.append({
                    "source": f"f:{file_path}",
                    "target": f"f:{target}",
                    "kind": "imports",
                })

    # Remove duplicate edges.
    seen = set()
    unique_edges = []
    for edge in edges:
        key = (edge["source"], edge["target"], edge["kind"])
        if key not in seen:
            seen.add(key)
            unique_edges.append(edge)

    return root, files, sorted(visible_dirs), nodes, unique_edges


def language_counts(files):
    mapping = {
        ".py": "Python", ".js": "JavaScript", ".jsx": "React",
        ".ts": "TypeScript", ".tsx": "TypeScript", ".java": "Java",
        ".c": "C", ".cpp": "C++", ".go": "Go", ".rs": "Rust",
        ".php": "PHP", ".rb": "Ruby", ".swift": "Swift",
        ".kt": "Kotlin", ".sql": "SQL", ".html": "HTML",
        ".css": "CSS", ".json": "JSON", ".md": "Markdown",
        ".sh": "Shell",
    }
    counts = Counter(mapping.get(Path(f).suffix.lower(), "Other") for f in files)
    return counts


def git_history(repo_path: str, limit: int = 8):
    try:
        result = subprocess.run(
            ["git", "-C", repo_path, "log", f"-{limit}",
             "--date=short", "--pretty=format:%h|%ad|%an|%s"],
            capture_output=True, text=True, timeout=12, check=False,
        )
        if result.returncode != 0:
            return []
        rows = []
        for line in result.stdout.splitlines():
            parts = line.split("|", 3)
            if len(parts) == 4:
                rows.append({
                    "hash": parts[0], "date": parts[1],
                    "author": parts[2], "message": parts[3],
                })
        return rows
    except (OSError, subprocess.SubprocessError):
        return []


def current_branch(repo_path: str):
    try:
        result = subprocess.run(
            ["git", "-C", repo_path, "branch", "--show-current"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        return result.stdout.strip() or "detached"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def safe_read_file(repo_path: str, relative_path: str, limit: int = 24000):
    root = Path(repo_path).resolve()
    target = (root / relative_path).resolve()
    if root not in target.parents and target != root:
        return "Path is outside the repository."
    if not target.is_file():
        return "File not found."
    try:
        return target.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError as error:
        return f"Could not read file: {error}"


# ============================================================
# INTERACTIVE ARCHITECTURE GRAPH (HTML CANVAS)
# ============================================================

def render_architecture_graph(nodes, edges, height=610):
    """Render an interactive, dependency-aware graph without extra Python packages."""
    payload = json.dumps({"nodes": nodes, "edges": edges}).replace("</", "<\\/")
    graph_html = r"""
    <html>
    <head>
    <style>
      * { box-sizing:border-box; }
      body { margin:0; background:#08111e; color:#dceafa; font-family:Inter,Arial,sans-serif; overflow:hidden; }
      #wrap { position:relative; width:100%; height:__HEIGHT__px; border:1px solid #1b3850;
              border-radius:13px; overflow:hidden; background:
              radial-gradient(circle at 50% 45%, rgba(18,70,94,.22), transparent 50%),
              radial-gradient(rgba(65,120,155,.12) 1px, transparent 1px);
              background-size:auto, 22px 22px; }
      canvas { width:100%; height:100%; display:block; cursor:grab; }
      canvas:active { cursor:grabbing; }
      .toolbar { position:absolute; top:12px; left:12px; display:flex; gap:7px; z-index:2; }
      button { border:1px solid #28506b; color:#cce8f7; background:rgba(9,24,40,.92);
               border-radius:8px; padding:7px 10px; cursor:pointer; font-size:11px; }
      button:hover { border-color:#20e6e0; color:#20e6e0; }
      .legend { position:absolute; bottom:12px; left:12px; padding:8px 10px; background:rgba(8,18,31,.88);
                border:1px solid #244057; border-radius:8px; font-size:10px; color:#9fb5c8; }
      .dot { display:inline-block; width:7px; height:7px; border-radius:50%; margin:0 4px 0 8px; }
      .details { position:absolute; top:12px; right:12px; width:215px; max-width:38%;
                 background:rgba(8,18,31,.94); border:1px solid #27516b; border-radius:10px;
                 padding:10px 12px; font-size:11px; pointer-events:none; }
      .details b { color:#21e6df; display:block; margin-bottom:5px; overflow-wrap:anywhere; }
      .details span { color:#9fb5c8; overflow-wrap:anywhere; }
      .hint { position:absolute; bottom:13px; right:13px; color:#7892aa; font-size:10px; }
    </style>
    </head>
    <body>
    <div id="wrap">
      <div class="toolbar">
        <button id="all">All nodes</button><button id="folders">Folders</button>
        <button id="files">Files</button><button id="reset">Reset view</button>
      </div>
      <div class="details" id="details"><b>Repository architecture</b><span>Click a node to inspect its path and relationships.</span></div>
      <canvas id="graph"></canvas>
      <div class="legend">
        <span class="dot" style="background:#20e6e0"></span>Folder
        <span class="dot" style="background:#4c9cff"></span>Source file
        <span class="dot" style="background:#b45cff"></span>Root
        <span class="dot" style="background:#e4b84f"></span>Import relation
      </div>
      <div class="hint">Drag to pan · Scroll to zoom · Click a node for details</div>
    </div>
    <script>
    const data = __DATA__;
    const canvas = document.getElementById('graph');
    const ctx = canvas.getContext('2d');
    const wrap = document.getElementById('wrap');
    const detail = document.getElementById('details');
    let W=0,H=0, scale=1, ox=0, oy=0, drag=null, selected=null, filter='all';
    const nodes = data.nodes.map((n,i) => ({
      ...n, x: Math.random()*800+100, y: Math.random()*500+80,
      vx:0, vy:0, r:n.kind==='root'?13:(n.kind==='folder'?8:5)
    }));
    const byId = new Map(nodes.map(n=>[n.id,n]));
    const edges = data.edges.map(e=>({...e,a:byId.get(e.source),b:byId.get(e.target)}))
                              .filter(e=>e.a&&e.b);
    function resize(){
      const rect=wrap.getBoundingClientRect(), dpr=window.devicePixelRatio||1;
      W=rect.width; H=rect.height; canvas.width=W*dpr; canvas.height=H*dpr;
      ctx.setTransform(dpr,0,0,dpr,0,0); if(!ox){ox=W/2;oy=H/2;} draw();
    }
    function visible(n){ return filter==='all'||(filter==='folders'&&n.kind!=='file')||(filter==='files'&&n.kind==='file'); }
    function draw(){
      ctx.clearRect(0,0,W,H);
      ctx.save(); ctx.translate(ox,oy); ctx.scale(scale,scale);
      // edges
      for(const e of edges){
        if(!visible(e.a)||!visible(e.b)) continue;
        ctx.beginPath(); ctx.moveTo(e.a.x,e.a.y); ctx.lineTo(e.b.x,e.b.y);
        ctx.strokeStyle=e.kind==='imports'?'rgba(228,184,79,.48)':'rgba(83,132,166,.18)';
        ctx.lineWidth=e.kind==='imports'?1.25:.75; ctx.stroke();
      }
      for(const n of nodes){
        if(!visible(n)) continue;
        const color=n.kind==='root'?'#b45cff':(n.kind==='folder'?'#20e6e0':'#4c9cff');
        ctx.beginPath(); ctx.arc(n.x,n.y,n.r+(selected===n.id?4:0),0,Math.PI*2);
        ctx.fillStyle=color; ctx.shadowColor=color; ctx.shadowBlur=selected===n.id?22:10; ctx.fill(); ctx.shadowBlur=0;
        if(selected===n.id){ctx.beginPath();ctx.arc(n.x,n.y,n.r+8,0,Math.PI*2);ctx.strokeStyle='#dff';ctx.lineWidth=1;ctx.stroke();}
        ctx.font=(n.kind==='root'?'bold 12px':'10px')+' Inter,Arial';
        ctx.fillStyle=n.kind==='root'?'#f1dcff':'#d3e5f4';
        ctx.fillText(n.label,n.x+n.r+5,n.y+3);
      }
      ctx.restore();
    }
    function tick(){
      // Lightweight force layout: edges attract; all nodes repel.
      for(let i=0;i<nodes.length;i++){
        const a=nodes[i]; if(a===drag?.node) continue;
        for(let j=i+1;j<nodes.length;j++){
          const b=nodes[j], dx=b.x-a.x,dy=b.y-a.y,d2=dx*dx+dy*dy+1;
          const force=Math.min(1.5,900/d2);
          a.vx-=dx*force*.012; a.vy-=dy*force*.012;
          b.vx+=dx*force*.012; b.vy+=dy*force*.012;
        }
      }
      for(const e of edges){
        const dx=e.b.x-e.a.x,dy=e.b.y-e.a.y,d=Math.sqrt(dx*dx+dy*dy)+.01;
        const target=e.kind==='imports'?135:75, f=(d-target)*.0007;
        e.a.vx+=dx/d*f; e.a.vy+=dy/d*f; e.b.vx-=dx/d*f; e.b.vy-=dy/d*f;
      }
      for(const n of nodes){
        if(n===drag?.node) continue;
        n.vx*=.91;n.vy*=.91;n.x+=n.vx;n.y+=n.vy;
      }
      draw(); requestAnimationFrame(tick);
    }
    function point(evt){const r=canvas.getBoundingClientRect();return {x:(evt.clientX-r.left-ox)/scale,y:(evt.clientY-r.top-oy)/scale};}
    function hit(p){let best=null,bd=18/scale;for(const n of nodes){if(!visible(n))continue;const d=Math.hypot(n.x-p.x,n.y-p.y);if(d<bd){best=n;bd=d;}}return best;}
    canvas.addEventListener('pointerdown',e=>{const p=point(e),n=hit(p);drag={node:n,lastX:e.clientX,lastY:e.clientY};canvas.setPointerCapture(e.pointerId);});
    canvas.addEventListener('pointermove',e=>{if(!drag)return;const dx=e.clientX-drag.lastX,dy=e.clientY-drag.lastY;drag.lastX=e.clientX;drag.lastY=e.clientY;if(drag.node){drag.node.x+=dx/scale;drag.node.y+=dy/scale;}else{ox+=dx;oy+=dy;}draw();});
    canvas.addEventListener('pointerup',()=>{if(drag?.node){selected=drag.node.id;const n=drag.node;const linked=edges.filter(e=>e.a===n||e.b===n).length;detail.innerHTML='<b></b><span></span>';detail.querySelector('b').textContent=n.label;detail.querySelector('span').textContent=n.path||'Repository root';detail.innerHTML += '<br><span>'+n.kind+' · '+linked+' connected relationships</span>'; }drag=null;draw();});
    canvas.addEventListener('wheel',e=>{e.preventDefault();const factor=e.deltaY<0?1.12:.89;scale=Math.max(.35,Math.min(2.6,scale*factor));draw();},{passive:false});
    document.getElementById('all').onclick=()=>{filter='all';draw();};
    document.getElementById('folders').onclick=()=>{filter='folders';draw();};
    document.getElementById('files').onclick=()=>{filter='files';draw();};
    document.getElementById('reset').onclick=()=>{scale=1;ox=W/2;oy=H/2;selected=null;detail.innerHTML='<b>Repository architecture</b><span>Click a node to inspect its path and relationships.</span>';draw();};
    window.addEventListener('resize',resize); resize(); tick();
    </script>
    </body></html>
    """
    graph_html = graph_html.replace("__HEIGHT__", str(height)).replace("__DATA__", payload)
    components.html(graph_html, height=height + 8, scrolling=False)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.markdown('<div class="brand">⌘ CodeLens <span style="font-size:.7rem;color:#b45cff">V3</span></div>', unsafe_allow_html=True)
    st.caption("AI CODE INTELLIGENCE PLATFORM")
    st.divider()
    st.markdown('<div class="eyebrow">Repository connection</div>', unsafe_allow_html=True)
    repo_url_input = st.text_input(
        "GitHub URL",
        value=st.session_state.repo_url or "",
        placeholder="https://github.com/owner/repository",
        label_visibility="collapsed",
    )
    if st.button("↻  Sync & Index Repository", use_container_width=True, type="primary"):
        if not repo_url_input.strip():
            st.error("Enter a GitHub repository URL.")
        elif not valid_github_url(repo_url_input):
            st.error("Enter a valid github.com/owner/repository URL.")
        else:
            try:
                with st.spinner("Cloning repository and indexing code..."):
                    load_pipeline.clear()
                    gc.collect()
                    repo_path, repo_id = clone_github_repository(repo_url=repo_url_input.strip())
                    indexed_chunks = index_repository(repo_path=repo_path, repo_id=repo_id)
                    st.session_state.repo_url = repo_url_input.strip()
                    st.session_state.repo_path = repo_path
                    st.session_state.repo_id = repo_id
                    st.session_state.indexed_chunks = indexed_chunks
                    st.session_state.messages = []
                    st.session_state.selected_file = None
                st.success("Repository synced and indexed.")
                st.rerun()
            except Exception as error:
                st.error(f"Repository analysis failed: {error}")

    st.divider()
    st.markdown('<div class="eyebrow">Workspace</div>', unsafe_allow_html=True)
    for label, icon in [
        ("Overview", "◫"), ("Architecture Graph", "⌘"),
        ("Code Explorer", "</>"), ("Git History", "⑂"),
        ("Insights", "◈"),
    ]:
        if st.button(f"{icon}  {label}", use_container_width=True,
                     type="primary" if st.session_state.active_view == label else "secondary",
                     key=f"nav_{label}"):
            st.session_state.active_view = label
            st.rerun()

    st.divider()
    st.markdown('<div class="eyebrow">V3 capabilities</div>', unsafe_allow_html=True)
    for item in ["✓ Hybrid Retrieval", "✓ Incremental Indexing",
                 "✓ Git Intelligence", "✓ Evidence Verification"]:
        st.markdown(f"<div style='color:#a8c2d5;padding:.25rem 0;font-size:.82rem'>{item}</div>", unsafe_allow_html=True)
    st.divider()
    if st.session_state.repo_id:
        st.markdown('<span class="status-pill">● REPOSITORY ACTIVE</span>', unsafe_allow_html=True)
        st.caption(f"ID · {st.session_state.repo_id[:18]}…")
        st.caption(f"Indexed chunks · {st.session_state.indexed_chunks}")
    else:
        st.caption("No repository connected")
    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ============================================================
# TOP BAR + REPOSITORY SNAPSHOT
# ============================================================

st.markdown(
    """
    <div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap">
      <div>
        <div class="eyebrow">Understand · Trace · Analyze · Evolve</div>
        <div class="hero-title">Code intelligence workspace</div>
        <div class="muted">Explore repository structure, relationships and code with grounded AI assistance.</div>
      </div>
      <div class="status-pill">● CODELENS V3 · READY</div>
    </div>
    """,
    unsafe_allow_html=True,
)

repo_ready = bool(st.session_state.repo_path and Path(st.session_state.repo_path).exists())
repo_data = None
if repo_ready:
    try:
        repo_data = scan_repository(st.session_state.repo_path)
    except Exception as error:
        st.error(f"Could not inspect repository files: {error}")
        repo_ready = False

if repo_ready:
    root, repo_files, repo_dirs, graph_nodes, graph_edges = repo_data
    languages = language_counts(repo_files)
    commits = git_history(st.session_state.repo_path)
    branch = current_branch(st.session_state.repo_path)
    import_edges = sum(edge["kind"] == "imports" for edge in graph_edges)
    repo_name = root.name
else:
    repo_files, repo_dirs, graph_nodes, graph_edges = [], [], [], []
    languages, commits, branch, import_edges, repo_name = Counter(), [], "—", 0, "No repository"

st.markdown("")
m1, m2, m3, m4, m5 = st.columns(5)
metrics = [
    (m1, "⌗", len(repo_files), "SOURCE FILES"),
    (m2, "▤", st.session_state.indexed_chunks, "INDEXED CHUNKS"),
    (m3, "◉", len(repo_dirs), "DIRECTORIES"),
    (m4, "⑂", len(commits), "RECENT COMMITS"),
    (m5, "⌘", len(languages), "LANGUAGES"),
]
for col, icon, value, label in metrics:
    with col:
        st.markdown(
            f'<div class="metric-card"><div class="metric-icon">{icon}</div>'
            f'<div class="metric-value">{value:,}</div>'
            f'<div class="metric-label">{label}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown("")
if repo_ready:
    st.markdown(
        f'<div class="panel" style="padding:.75rem 1rem;display:flex;justify-content:space-between;'
        f'gap:1rem;flex-wrap:wrap"><div><span class="muted">ACTIVE REPOSITORY</span><br>'
        f'<b>{html.escape(repo_name)}</b> <span class="muted">· {html.escape(st.session_state.repo_url or "")}</span></div>'
        f'<div><span class="status-pill">● INDEXED</span> '
        f'<span class="muted" style="margin-left:10px">Branch: {html.escape(branch)}</span></div></div>',
        unsafe_allow_html=True,
    )
else:
    st.info("Connect a GitHub repository from the sidebar to populate the architecture graph, explorer, metrics and AI assistant.")


# ============================================================
# MAIN WORKSPACE
# ============================================================

if st.session_state.active_view == "Architecture Graph":
    left, centre, right = st.columns([1.05, 3.3, 1.45], gap="medium")

    with left:
        st.markdown('<div class="panel-title">▣ Repository Explorer</div>', unsafe_allow_html=True)
        st.caption("Browse folders and source files")
        if repo_ready:
            options = [""] + repo_files
            selected = st.selectbox(
                "Select a file",
                options,
                index=(options.index(st.session_state.selected_file)
                       if st.session_state.selected_file in options else 0),
                format_func=lambda x: "Choose file…" if not x else x,
                label_visibility="collapsed",
            )
            if selected:
                st.session_state.selected_file = selected
            st.markdown("**Top-level structure**")
            for entry in sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
                if entry.name in SKIP_DIRS or entry.name.startswith(".git"):
                    continue
                icon = "📁" if entry.is_dir() else "📄"
                st.caption(f"{icon}  {entry.name}")
            st.caption(f"{len(repo_files)} source files scanned")
        else:
            st.caption("Connect a repository to browse its structure.")

    with centre:
        st.markdown('<div class="panel-title">⌘ Repository Architecture</div>', unsafe_allow_html=True)
        st.caption(f"Interactive file/folder graph · {len(graph_nodes)} nodes · {len(graph_edges)} relationships · {import_edges} detected Python imports")
        if repo_ready and graph_nodes:
            render_architecture_graph(graph_nodes, graph_edges, height=570)
        else:
            st.markdown('<div class="panel" style="height:420px;display:flex;align-items:center;justify-content:center;color:#8fa8bf">Architecture graph will appear after repository indexing.</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel-title">✧ Ask CodeLens</div>', unsafe_allow_html=True)
        st.caption("Ask about code, structure or repository changes.")
        quick_questions = [
            "What is the main purpose of this repository?",
            "Explain the overall architecture.",
            "How does the RAG pipeline work?",
            "What are the latest code changes?",
        ]
        for i, prompt in enumerate(quick_questions):
            if st.button(prompt, key=f"quick_{i}", use_container_width=True, disabled=not repo_ready):
                st.session_state.pending_question = prompt
                st.rerun()

        # Use explicit HTML chat cards rather than Streamlit's default chat
        # renderer so message text remains readable across Streamlit themes.
        for message in st.session_state.messages[-6:]:
            role_label = "YOU" if message.get("role") == "user" else "CODELENS AI"
            safe_message = html.escape(str(message.get("content", "")))
            st.markdown(
                f'<div class="cl-chat-card"><div class="cl-chat-role">{role_label}</div>'
                f'<div class="cl-chat-content">{safe_message}</div></div>',
                unsafe_allow_html=True,
            )

        with st.form("ask_codelens_form", clear_on_submit=True):
            prompt = st.text_input("Ask about your repository", placeholder="Ask anything about your code…", label_visibility="collapsed", disabled=not repo_ready)
            submitted = st.form_submit_button("➤  Ask CodeLens", use_container_width=True, disabled=not repo_ready)

        pending = st.session_state.pop("pending_question", None)
        question = pending or (prompt.strip() if submitted else "")
        if question:
            st.session_state.messages.append({"role": "user", "content": question})
            try:
                with st.spinner("Tracing repository context…"):
                    pipeline = load_pipeline()
                    answer = pipeline.ask(
                        question=question,
                        repo_id=st.session_state.repo_id,
                        repo_path=st.session_state.repo_path,
                    )
                    verification = pipeline.last_verification or {}
                    context = pipeline.last_context or ""
                st.session_state.messages.append({"role": "assistant", "content": answer})
                st.session_state.last_verification = verification
                st.session_state.last_context = context
                st.rerun()
            except Exception as error:
                st.session_state.messages.append({"role": "assistant", "content": f"Analysis failed: {error}"})
                st.rerun()

    if st.session_state.get("last_verification") is not None:
        verification = st.session_state.last_verification or {}
        verified = verification.get("verified_count")
        rejected = verification.get("rejected_count")
        st.markdown("")
        v1, v2, v3 = st.columns([1, 1, 2])
        with v1:
            st.metric("Verified evidence", verified if verified is not None else "—")
        with v2:
            st.metric("Rejected evidence", rejected if rejected is not None else "—")
        with v3:
            status = verification.get("status", "metadata" if verified is None else "checked")
            st.caption(f"Evidence status · {status}")
        if verification.get("rejected_evidence"):
            with st.expander("View rejected evidence and reasons"):
                st.json(verification["rejected_evidence"])
        if st.session_state.get("last_context"):
            with st.expander("Inspect retrieved context"):
                st.code(st.session_state.last_context, language="text")

elif st.session_state.active_view == "Code Explorer":
    st.markdown('<div class="panel-title">⌘ Code Explorer</div>', unsafe_allow_html=True)
    if repo_ready and repo_files:
        selected = st.selectbox("Repository file", repo_files, key="explorer_file")
        code = safe_read_file(st.session_state.repo_path, selected)
        ext = Path(selected).suffix.lower().lstrip(".")
        st.caption(f"{selected} · {len(code.splitlines())} displayed lines")
        st.code(code, language=ext if ext else "text", line_numbers=True)
    else:
        st.info("Connect a repository to inspect source files.")

elif st.session_state.active_view == "Git History":
    st.markdown('<div class="panel-title">⑂ Git Intelligence · Recent commits</div>', unsafe_allow_html=True)
    if repo_ready:
        st.caption(f"Current branch: {branch}")
        if commits:
            for commit in commits:
                with st.container(border=True):
                    a, b = st.columns([1, 5])
                    a.code(commit["hash"])
                    b.markdown(f"**{html.escape(commit['message'])}**")
                    b.caption(f"{commit['date']} · {commit['author']}")
        else:
            st.info("No Git commit history could be read for this repository.")
    else:
        st.info("Connect a Git repository to view commit history.")

elif st.session_state.active_view == "Insights":
    st.markdown('<div class="panel-title">◈ Repository Insights</div>', unsafe_allow_html=True)
    if repo_ready:
        a, b = st.columns(2)
        with a:
            st.markdown("**Language distribution**")
            if languages:
                st.bar_chart(dict(languages), color="#20e6e0")
            else:
                st.caption("No supported source files detected.")
        with b:
            st.markdown("**Repository composition**")
            st.metric("Directories", len(repo_dirs))
            st.metric("Source files", len(repo_files))
            st.metric("Detected Python import links", import_edges)
            st.metric("Indexed chunks", st.session_state.indexed_chunks)
        st.caption("Language and file metrics are calculated from the cloned working tree. Chunk count is returned by the indexing pipeline.")
    else:
        st.info("Connect a repository to generate insights.")

else:  # Overview
    st.markdown('<div class="panel-title">◫ Repository Overview</div>', unsafe_allow_html=True)
    if repo_ready:
        x, y = st.columns(2)
        with x:
            st.markdown("**Repository snapshot**")
            st.write(f"Name: `{repo_name}`")
            st.write(f"Branch: `{branch}`")
            st.write(f"Source files: `{len(repo_files)}`")
            st.write(f"Directories: `{len(repo_dirs)}`")
            st.write(f"Indexed chunks: `{st.session_state.indexed_chunks}`")
        with y:
            st.markdown("**Latest activity**")
            for commit in commits[:5]:
                st.markdown(f"`{commit['hash']}` · {html.escape(commit['message'])}")
                st.caption(f"{commit['date']} · {commit['author']}")
        st.markdown("**Detected languages**")
        st.write(" · ".join(f"{name} ({count})" for name, count in languages.most_common()))
    else:
        st.info("Start by connecting a GitHub repository from the sidebar.")


# ============================================================
# FOOTER
# ============================================================

st.markdown("---")
st.markdown(
    '<div style="display:flex;justify-content:space-between;flex-wrap:wrap;color:#7189a1;font-size:.72rem">'
    '<span>⌘ CodeLens V3 · AI-powered repository intelligence</span>'
    '<span>Hybrid Retrieval · Git Intelligence · Incremental Indexing · Evidence Verification</span>'
    '</div>',
    unsafe_allow_html=True,
)
