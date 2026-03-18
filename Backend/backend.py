from flask import Flask, request, jsonify
import re
import random

app = Flask(__name__)

def extract_function_details(code):
    match = re.search(r"def\s+(\w+)\((.*?)\):", code)
    
    if not match:
        return None, []
    
    func_name = match.group(1)
    params = match.group(2).split(",")
    params = [p.strip() for p in params if p.strip()]
    
    return func_name, params


def generate_test_cases(func_name, params):
    test_cases = []

    for _ in range(3):
        inputs = tuple(random.randint(-10, 10) for _ in params)

        try:
            local_env = {}
            exec_code = f"""
{func_name} = None
{request.json.get("code")}
"""
            exec(exec_code, {}, local_env)

            func = local_env.get(func_name)
            expected = func(*inputs)

        except:
            expected = 0

        test_cases.append({
            "input": inputs,
            "expected": expected
        })

    return test_cases


def generate_edge_cases(func_name, params):
    edge_cases = []

    edge_inputs_list = [
        tuple(0 for _ in params),
        tuple(-1 for _ in params),
        tuple(999999 for _ in params),
    ]

    for inputs in edge_inputs_list:
        try:
            local_env = {}
            exec(request.json.get("code"), {}, local_env)
            func = local_env.get(func_name)
            expected = func(*inputs)
        except:
            expected = "Error"

        edge_cases.append({
            "input": inputs,
            "expected": expected
        })

    return edge_cases


def generate_coverage(code):
    if "if" in code:
        return "Conditional logic detected. Ensure both branches are tested."
    elif "for" in code or "while" in code:
        return "Loop detected. Test with multiple iterations."
    else:
        return "Basic function. Add boundary and edge case tests."

@app.route("/generate", methods=["POST"])
def generate():
    data = request.json
    code = data.get("code", "")

    func_name, params = extract_function_details(code)

    if not func_name:
        return jsonify({"error": "Invalid function format"})

    test_cases = generate_test_cases(func_name, params)
    edge_cases = generate_edge_cases(func_name, params)
    coverage = generate_coverage(code)

    return jsonify({
        "test_cases": test_cases,
        "edge_cases": edge_cases,
        "coverage": coverage
    })


# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)