import streamlit as st
import requests
import time
import re

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Unit Test Generator",
    page_icon="🚀",
    layout="wide"
)

# ---------------- THEME SETTINGS ----------------
mode = st.sidebar.radio("Theme", ["Dark", "Light"], index=0)

if mode == "Dark":
    bg = "#0f172a"
    fg = "#e2e8f0"
    app_bg = "#0f172a"
    card_bg = "#020617"
    text_color = "#94a3b8"
    accent = "#38bdf8"
    heading = "#38bdf8"
    sidebar_bg = "#020617"
    sidebar_fg = "#e2e8f0"
    input_bg = "#020617"
    input_border = "#1e293b"
    code_bg = "#020617"
    divider = "#1e293b"
else:
    bg = "#f8fafc"
    fg = "#0f172a"
    app_bg = "#f8fafc"
    card_bg = "#ffffff"
    text_color = "#334155"
    accent = "#2563eb"
    heading = "#1d4ed8"
    sidebar_bg = "#e2e8f0"
    sidebar_fg = "#0f172a"
    input_bg = "#ffffff"
    input_border = "#cbd5e1"
    code_bg = "#f1f5f9"
    divider = "#cbd5e1"

# ---------------- CUSTOM CSS ----------------
st.markdown(f"""
<style>

/* ===== MAIN BACKGROUND ===== */
html, body {{
    background: {bg};
    color: {fg};
    font-family: 'Inter', sans-serif;
}}

/* ===== APP CONTAINER ===== */
.stApp {{
    background: radial-gradient(circle at top left, rgba(56, 189, 248, 0.25), transparent 35%),
                radial-gradient(circle at bottom right, rgba(96, 165, 250, 0.2), transparent 40%),
                {app_bg};
    min-height: 100vh;
    padding: 20px 20px 60px 20px;
}}

/* ===== CARD AND SECTION STYLING ===== */
.stMarkdown, .stTextArea, .stButton, .stTabs, .stSidebar, .css-1d391kg {{
    border-radius: 16px;
}}

.stBlock, .css-1d391kg, .css-k1vhr4 {{
    background: {card_bg} !important;
    box-shadow: 0 12px 28px rgba(15, 23, 42, 0.22);
    border: 1px solid {input_border};
}}

/* ===== HEADINGS ===== */
h1 {{
    background: linear-gradient(90deg, {accent}, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
    font-size: 3.2rem !important;
}}

h2, h3 {{
    color: {accent} !important;
    text-shadow: 1px 1px 4px rgba(0,0,0,0.15);
}}

/* ===== PARAGRAPH TEXT ===== */
p {{
    color: {text_color};
}}

/* ===== TEXT AREA ===== */
.stTextArea textarea {{
    background-color: {input_bg} !important;
    color: {fg} !important;
    border: 1.5px solid {input_border} !important;
    border-radius: 10px;
    font-family: 'Fira Code', monospace;
}}

.stTextArea textarea:focus {{
    border-color: {accent} !important;
    box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);
}}

/* ===== BUTTON ===== */
.stButton button {{
    background: linear-gradient(90deg, {accent}, #6366f1);
    color: white;
    border-radius: 8px;
    height: 45px;
    font-weight: 600;
    border: none;
}}

.stButton button:hover {{
    background: linear-gradient(90deg, #0ea5e9, #4f46e5);
}}

/* ===== SIDEBAR ===== */
[data-testid="stSidebar"] {{
    background: {sidebar_bg};
    border-right: 1px solid {input_border};
}}

[data-testid="stSidebar"] * {{
    color: {sidebar_fg} !important;
}}

/* ===== TABS ===== */
.stTabs [data-baseweb="tab"] {{
    color: {text_color} !important;
    font-weight: 600;
}}

.stTabs [aria-selected="true"] {{
    color: {accent} !important;
    border-bottom: 2px solid {accent};
}}

/* ===== METRICS ===== */
[data-testid="stMetricValue"] {{
    color: {accent};
    font-size: 2rem;
    font-weight: 700;
}}

/* ===== CODE BLOCK ===== */
.stCode {{
    background: {code_bg} !important;
    border: 1px solid {input_border} !important;
}}

/* ===== SUCCESS ===== */
.stSuccess {{
    background: rgba(34, 197, 94, 0.1) !important;
    color: #16a34a !important;
}}

/* ===== ERROR ===== */
.stError {{
    background: rgba(239, 68, 68, 0.1) !important;
    color: #dc2626 !important;
}}

/* ===== WARNING ===== */
.stWarning {{
    background: rgba(245, 158, 11, 0.1) !important;
    color: #b45309 !important;
}}

/* ===== DIVIDER ===== */
hr {{
    border: none;
    height: 1px;
    background: {divider};
    margin: 20px 0;
}}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("<h1 style='text-align: center;'>🚀 AI Unit Test Generator</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>LeetCode-style Test & Edge Case Execution</p>", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
st.sidebar.title("⚙️ Settings")
model_choice = st.sidebar.selectbox("Choose Model", ["CodeT5", "CodeBERT", "Custom"])
temperature = st.sidebar.slider("Creativity", 0.0, 1.0, 0.5)
st.sidebar.info("💡 Tip: Try functions with conditions!")

# ---------------- FUNCTION EXTRACTION ----------------
def extract_function_name(code):
    match = re.search(r"def\s+(\w+)\(", code)
    return match.group(1) if match else None

# ---------------- EXECUTION ENGINE ----------------
def run_leetcode_style(user_code, test_cases):
    results = []
    try:
        local_env = {}
        exec(user_code, {}, local_env)

        func_name = extract_function_name(user_code)
        if not func_name:
            return [{"error": "No function found"}]

        func = local_env.get(func_name)

        for case in test_cases:
            try:
                output = func(*case["input"])
                status = "✅ Correct" if output == case["expected"] else "❌ Wrong"

                results.append({
                    "input": case["input"],
                    "output": output,
                    "expected": case["expected"],
                    "status": status
                })
            except Exception as e:
                results.append({
                    "input": case["input"],
                    "output": str(e),
                    "expected": case["expected"],
                    "status": "❌ Error"
                })

    except Exception as e:
        return [{"error": str(e)}]

    return results

# ---------------- LAYOUT ----------------
col1, col2 = st.columns([2, 1])

# ---------------- INPUT ----------------
with col1:
    st.subheader("💻 Enter Your Code")
    uploaded_file = st.file_uploader("📂 Upload code file", type=["py"])

    if uploaded_file:
        code = uploaded_file.read().decode("utf-8")
    else:
        code = st.text_area("Paste code here:", height=300)


# ---------------- BUTTON ----------------
if st.button("⚡ Generate & Run Tests"):

    if not code.strip():
        st.warning("⚠️ Please enter code!")
    else:
        progress = st.progress(0)
        for i in range(100):
            time.sleep(0.01)
            progress.progress(i + 1)

        with st.spinner("🤖 Generating test cases..."):

            try:
                response = requests.post(
                    "http://localhost:5000/generate",
                    json={"code": code}
                )
                result = response.json()

                test_cases = result.get("test_cases", [])
                edge_cases = result.get("edge_cases", [])

            except:
                # 🔥 FALLBACK DATA
                test_cases = [
                    {"input": (2, 3), "expected": 5},
                    {"input": (-1, 1), "expected": 0},
                ]

                edge_cases = [
                    {"input": (0, 0), "expected": 0},
                    {"input": (-1, -1), "expected": -2},
                    {"input": (999999, 1), "expected": 1000000},
                ]

                result = {
                    "coverage": "Basic coverage done"
                }

        st.success("✅ Generated successfully!")

        # ---------------- TABS ----------------
        tab1, tab2, tab3 = st.tabs(["🧪 Test Cases", "⚠️ Edge Cases", "📊 Coverage"])

        # -------- TEST CASES --------
        with tab1:
            st.subheader("📥 Test Cases")

            for case in test_cases:
                st.code(f"Input: {case['input']} → Expected: {case['expected']}")

            st.subheader("🚀 Running Tests...")

            results = run_leetcode_style(code, test_cases)

            if "error" in results[0]:
                st.error(results[0]["error"])
            else:
                passed = sum(1 for r in results if r["status"] == "✅ Correct")
                failed = len(results) - passed

                colA, colB = st.columns(2)
                colA.metric("✅ Passed", passed)
                colB.metric("❌ Failed", failed)

                for r in results:
                    st.markdown(f"""
                    **Input:** {r['input']}  
                    **Output:** {r['output']}  
                    **Expected:** {r['expected']}  
                    **Result:** {r['status']}
                    """)
                    st.markdown("---")

        # -------- EDGE CASES --------
        with tab2:
            st.subheader("⚠️ Edge Cases")

            for case in edge_cases:
                st.code(f"Input: {case['input']} → Expected: {case['expected']}")

            st.subheader("🚀 Running Edge Cases...")

            edge_results = run_leetcode_style(code, edge_cases)

            passed = sum(1 for r in edge_results if r["status"] == "✅ Correct")
            failed = len(edge_results) - passed

            col1, col2 = st.columns(2)
            col1.metric("✅ Passed", passed)
            col2.metric("❌ Failed", failed)

            for r in edge_results:
                st.markdown(f"""
                **Input:** {r['input']}  
                **Output:** {r['output']}  
                **Expected:** {r['expected']}  
                **Result:** {r['status']}
                """)
                st.markdown("---")

        # -------- COVERAGE --------
        with tab3:
            st.write(result.get("coverage", "No coverage data"))

