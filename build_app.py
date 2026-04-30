import json
import os

# 1. Load your actual problem data from the local JSON
try:
    with open('problem_db.json', 'r', encoding='utf-8') as f:
        problems_json = f.read()
except FileNotFoundError:
    print("Error: problems_db.json not found in this directory!")
    problems_json = "[]"

# 2. Define the full HTML structure (Combining your UI + the logic)
full_app_code = r"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Intuition Master</title>
    <link rel="manifest" id="pwa-manifest">
    <meta name="theme-color" content="#080a0e">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <script src="https://cdn.tailwindcss.com"></script>
    <script src="https://unpkg.com/lucide@latest"></script>
    <script>
        window.MathJax = {
            tex: { inlineMath: [['$', '$'], ['\\(', '\\)']] },
            svg: { fontCache: 'global' }
        };
    </script>
    <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #080a0e; --surface: #0f1117; --surface2: #161b24;
            --border: #1e2533; --border2: #252d3e; --text: #e8edf5;
            --muted: #5a6a85; --accent: #4f8ef7; --accent2: #7c5cfc;
            --green: #22d37a; --red: #f05252; --orange: #f97316;
            --streak-glow: rgba(249,115,22,0.4);
        }
        * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
        body {
            font-family: 'Space Grotesk', sans-serif;
            background-color: var(--bg); color: var(--text);
            overflow: hidden; height: 100dvh; display: flex;
            flex-direction: column; position: fixed; width: 100%;
        }
        .mono { font-family: 'JetBrains Mono', monospace; }
        .hide-scrollbar::-webkit-scrollbar { display: none; }
        #problem-card { transition: transform 0.35s cubic-bezier(.4,0,.2,1), opacity 0.35s ease; }
        #problem-card.slide-in { animation: slideIn 0.38s cubic-bezier(.4,0,.2,1) forwards; }
        @keyframes slideIn { from { transform: translateY(30px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }
        .algo-btn {
            background: var(--surface); border: 1px solid var(--border);
            border-radius: 1rem; padding: 0.8rem 0.3rem; display: flex;
            flex-direction: column; align-items: center; gap: 4px;
            cursor: pointer; transition: transform 0.1s ease;
        }
        .algo-btn:active { transform: scale(0.92); }
        .constraint-blur { filter: blur(8px); cursor: pointer; transition: filter 0.25s ease; }
        .revealed { filter: blur(0); }
        .streak-glow { text-shadow: 0 0 15px var(--streak-glow); }
        mjx-container { color: #93bbfe !important; }
        #feedback-ui.hidden { display: none; }
    </style>
</head>
<body>

<header class="p-4 border-b border-[#1e2533] flex justify-between items-center bg-[#0f1117]">
    <div class="flex items-center gap-2">
        <div class="bg-gradient-to-br from-[#7c5cfc] to-[#4f8ef7] p-1.5 rounded-lg">
            <i data-lucide="cpu" class="w-4 h-4 text-white"></i>
        </div>
        <span class="font-bold text-xs tracking-widest uppercase">Intuition<span class="text-[#4f8ef7]">Master</span></span>
    </div>
    <div class="flex gap-4 items-center">
        <div class="text-right">
            <div class="text-[8px] font-bold text-[#5a6a85] uppercase">streak</div>
            <div id="streak-count" class="text-xl font-black text-[#f97316] leading-none">0</div>
        </div>
        <button onclick="openSettings()" class="bg-[#161b24] border border-[#1e2533] p-1.5 rounded-lg">
            <i data-lucide="settings" class="w-4 h-4 text-[#5a6a85]"></i>
        </button>
    </div>
</header>

<main class="flex-1 relative p-3 flex flex-col overflow-hidden">
    <div id="problem-card" class="bg-[#0f1117] border border-[#1e2533] rounded-[24px] p-5 flex-1 flex flex-col overflow-hidden relative">
        <div class="flex justify-between items-center mb-3">
            <span id="prob-difficulty" class="mono text-[10px] font-bold px-2 py-1 rounded-full border"></span>
            <span id="prob-num" class="text-[10px] text-[#5a6a85] font-mono"></span>
        </div>
        <h1 id="prob-title" class="text-lg font-bold mb-3 leading-tight"></h1>
        <div id="prob-desc" class="overflow-y-auto text-[13px] leading-relaxed text-[#8899bb] pr-2"></div>
        
        <div class="mt-4 pt-4 border-t border-[#1e2533]">
            <div class="flex justify-between items-center mb-2">
                <span class="text-[9px] font-bold text-[#5a6a85] uppercase">Constraints</span>
                <span id="hint-label" class="text-[9px] font-bold text-[#4f8ef7] animate-pulse">TAP TO REVEAL</span>
            </div>
            <div id="prob-constraints" class="constraint-blur mono bg-[#0a0d14] p-3 rounded-xl text-[11px] border border-[#1e2533]" onclick="revealConstraints()"></div>
        </div>
    </div>

    <div id="feedback-ui" class="hidden absolute inset-0 bg-[#080a0e]/90 backdrop-blur-xl z-20 flex flex-col justify-end p-4">
        <div class="bg-[#0f1117] border border-[#252d3e] p-6 rounded-[24px]">
            <div id="feedback-status" class="text-3xl font-black mb-1"></div>
            <div id="feedback-subtitle" class="text-sm text-[#5a6a85] mb-4"></div>
            <div id="correct-tags" class="flex flex-wrap gap-2 mb-4"></div>
            <div class="bg-[#161b24] p-3 rounded-xl border border-[#252d3e] mb-5">
                <div class="text-[9px] font-bold text-[#4f8ef7] uppercase mb-1">💡 Intuition Tip</div>
                <p id="solution-tip" class="text-xs leading-normal text-[#e8edf5]"></p>
            </div>
            <button onclick="nextProblem()" class="w-full bg-gradient-to-r from-[#7c5cfc] to-[#4f8ef7] text-white font-bold py-4 rounded-2xl text-sm uppercase">Next Problem →</button>
        </div>
    </div>
</main>

<footer class="p-3 bg-[#0f1117] border-t border-[#1e2533]">
    <div class="grid grid-cols-4 gap-2 mb-2">
        <button class="algo-btn" onclick="checkAnswer('DP')"><i data-lucide="layers" class="w-4 h-4 text-purple-400"></i><span class="text-[8px] font-bold">DP</span></button>
        <button class="algo-btn" onclick="checkAnswer('Greedy')"><i data-lucide="zap" class="w-4 h-4 text-green-400"></i><span class="text-[8px] font-bold">GREEDY</span></button>
        <button class="algo-btn" onclick="checkAnswer('Binary Search')"><i data-lucide="search" class="w-4 h-4 text-blue-400"></i><span class="text-[8px] font-bold">BINARY</span></button>
        <button class="algo-btn" onclick="checkAnswer('Graphs')"><i data-lucide="share-2" class="w-4 h-4 text-red-400"></i><span class="text-[8px] font-bold">GRAPHS</span></button>
    </div>
    <div class="grid grid-cols-4 gap-2">
        <button class="algo-btn" onclick="checkAnswer('Math')"><i data-lucide="sigma" class="w-4 h-4 text-pink-400"></i><span class="text-[8px] font-bold">MATH</span></button>
        <button class="algo-btn" onclick="checkAnswer('Two Pointers')"><i data-lucide="move-horizontal" class="w-4 h-4 text-orange-400"></i><span class="text-[8px] font-bold">POINTERS</span></button>
        <button class="algo-btn" onclick="checkAnswer('Data Structures')"><i data-lucide="database" class="w-4 h-4 text-yellow-400"></i><span class="text-[8px] font-bold">DATA STR</span></button>
        <button class="algo-btn" onclick="checkAnswer('Constructive')"><i data-lucide="puzzle" class="w-4 h-4 text-cyan-400"></i><span class="text-[8px] font-bold">CONSTRUCT</span></button>
    </div>
</footer>

<div id="settings-modal" class="hidden fixed inset-0 bg-[#080a0e]/95 backdrop-blur-md z-50 flex items-center justify-center p-6">
    <div class="bg-[#0f1117] border border-[#252d3e] p-6 rounded-[24px] w-full max-w-sm text-center">
        <h2 class="text-xl font-bold mb-4">Settings & Stats</h2>
        <div class="grid grid-cols-2 gap-4 mb-6">
            <div class="bg-[#161b24] p-3 rounded-xl border border-[#1e2533]">
                <div id="stat-correct" class="text-2xl font-black text-[#22d37a]">0</div>
                <div class="text-[9px] text-[#5a6a85] font-bold">CORRECT</div>
            </div>
            <div class="bg-[#161b24] p-3 rounded-xl border border-[#1e2533]">
                <div id="stat-acc" class="text-2xl font-black text-[#4f8ef7]">0%</div>
                <div class="text-[9px] text-[#5a6a85] font-bold">ACCURACY</div>
            </div>
        </div>
        <div class="flex gap-2">
            <button onclick="resetProgress()" class="flex-1 bg-[#161b24] text-red-500 font-bold py-3 rounded-xl text-xs border border-[#1e2533]">RESET</button>
            <button onclick="closeSettings()" class="flex-1 bg-white text-black font-bold py-3 rounded-xl text-xs">CLOSE</button>
        </div>
    </div>
</div>

<script>
const problemDatabase = """ + problems_json + """;

const tips = {
    "dp": "Optimal substructure & overlapping subproblems. If n is small (~20), try Bitmask. If larger, check if state depends on previous results.",
    "greedy": "Local optimal choice. Prove with exchange argument. Common in sorting or sweep-line.",
    "binary search": "Monotonicity is key. If f(x) is true for all x > k, binary search the threshold k.",
    "graphs": "BFS for shortest path, DFS for connectivity. DSU is great for offline merging.",
    "math": "Look for GCD, Primes, or Combinatorics. Modulo arithmetic usually suggests Math.",
    "two pointers": "Common for subarrays or pairs in sorted arrays.",
    "data structures": "Segment Trees or Fenwick for range updates/queries. Use Suffix Array for string patterns.",
    "constructive": "Build a specific solution. Try small N patterns and generalize."
};

let state = {
    db: [...problemDatabase],
    idx: Math.floor(Math.random() * problemDatabase.length),
    streak: parseInt(localStorage.getItem('im_streak')) || 0,
    totalCorrect: parseInt(localStorage.getItem('im_correct')) || 0,
    totalWrong: parseInt(localStorage.getItem('im_wrong')) || 0,
    answered: false
};

const MATCH_MAP = {
    'dp': ['dp'], 'greedy': ['greedy'], 'binary search': ['binary search'], 
    'graphs': ['graphs', 'dfs', 'dsu', 'trees'], 'math': ['math', 'number theory'], 
    'two pointers': ['two pointers'], 'data structures': ['data structures', 'sortings'], 
    'constructive': ['constructive algorithms', 'implementation']
};

function render() {
    const p = state.db[state.idx];
    document.getElementById('prob-title').textContent = p.title;
    document.getElementById('prob-desc').innerHTML = p.desc;
    document.getElementById('prob-constraints').textContent = p.constraints;
    document.getElementById('prob-difficulty').textContent = `CF ${p.difficulty}`;
    document.getElementById('streak-count').textContent = state.streak;
    
    state.answered = false;
    const cEl = document.getElementById('prob-constraints');
    cEl.classList.add('constraint-blur');
    cEl.classList.remove('revealed');
    document.getElementById('hint-label').style.display = 'block';
    document.getElementById('feedback-ui').classList.add('hidden');
    
    if (window.MathJax) MathJax.typesetPromise().catch(()=>{});
}

function checkAnswer(guess) {
    if (state.answered) return;
    state.answered = true;
    const p = state.db[state.idx];
    const tagSet = p.tags.map(t => t.toLowerCase());
    const match = (MATCH_MAP[guess.toLowerCase()] || []).some(m => tagSet.some(t => t.includes(m)));
    
    const ui = document.getElementById('feedback-ui');
    const status = document.getElementById('feedback-status');
    ui.classList.remove('hidden');
    
    if (match) {
        state.streak++; state.totalCorrect++;
        status.textContent = 'Correct!'; status.style.color = '#22d37a';
    } else {
        state.streak = 0; state.totalWrong++;
        status.textContent = 'Wrong.'; status.style.color = '#f05252';
    }
    
    document.getElementById('correct-tags').innerHTML = p.tags.map(t => `<span class="bg-[#161b24] text-[10px] px-2 py-1 rounded border border-[#252d3e] text-[#5a6a85]">${t}</span>`).join('');
    document.getElementById('solution-tip').textContent = tips[guess.toLowerCase()] || tips['constructive'];
    
    localStorage.setItem('im_streak', state.streak);
    localStorage.setItem('im_correct', state.totalCorrect);
    localStorage.setItem('im_wrong', state.totalWrong);
}

function revealConstraints() { 
    document.getElementById('prob-constraints').classList.remove('constraint-blur');
    document.getElementById('prob-constraints').classList.add('revealed');
    document.getElementById('hint-label').style.display = 'none';
}

function nextProblem() {
    state.idx = Math.floor(Math.random() * state.db.length);
    render();
}

function openSettings() { document.getElementById('settings-modal').classList.remove('hidden'); 
    document.getElementById('stat-correct').textContent = state.totalCorrect;
    const total = state.totalCorrect + state.totalWrong;
    document.getElementById('stat-acc').textContent = total === 0 ? '0%' : Math.round(state.totalCorrect/total*100) + '%';
}
function closeSettings() { document.getElementById('settings-modal').classList.add('hidden'); }
function resetProgress() { localStorage.clear(); location.reload(); }

render();
lucide.createIcons();
</script>
</body>
</html>"""

# 3. Write to file
with open('index.html', 'w', encoding='utf-8') as f:
    f.write(full_app_code)

print("--- Build Complete ---")
print(f"Loaded {len(json.loads(problems_json))} problems.")
print("Open index.html to start training.")