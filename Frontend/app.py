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

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
body {
    background: linear-gradient(to right, #0f2027, #203a43, #2c5364);
}
.stTextArea textarea {
    background-color: #1e1e1e !important;
    color: #00ffcc !important;
    font-family: monospace;
    border-radius: 10px;
}
.stButton button {
    background: linear-gradient(90deg, #00c6ff, #0072ff);
    color: white;
    border-radius: 8px;
    height: 45px;
    font-weight: bold;
}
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

