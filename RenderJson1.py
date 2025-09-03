import json
import re

ENUM_MAP = {
    "operationAddSubOnly": ["+", "-"],
    "compareSigns": ["<", ">", "="],
}

def make_static(value: str):
    return {"type": "string", "get": "static", "parameter": {"value": value}}

def make_operation_list(symbol: str, exp: str):
    numbers = re.findall(r"\d+", exp)
    return {
        "type": "operationList",
        "get": "getOperationList",
        "parameter": {
            "numberCount": {
                "type": "integer",
                "get": "randomNumberInteger",
                "min": len(numbers),
                "max": len(numbers)
            },
            "numberConfig": {
                "type": "integer",
                "get": "randomNumberInteger",
                "min": min(map(int, numbers)),
                "max": max(map(int, numbers))
            },
            "operationConfig": {
                "type": "string",
                "get": "randomFromEnum",
                "parameter": {"enum": "operationAddSubOnly"}
            },
            "symbol": symbol
        }
    }

def make_compare(symbol: str):
    return {
        "type": "string",
        "get": "randomFromEnum",
        "parameter": {"enum": "compareSigns", "symbol": symbol}
    }

def detect_end_sign(problem: str) -> str:
    if "= _" in problem:
        return "= _"
    if "= ?" in problem:
        return "= ?"
    if re.search(r"=\s*(,|\.|$)", problem):  # chỉ có dấu "="
        return "="
    return ""

def render_problem_to_json(problem: str):
    """Sinh ra JSON câu hỏi"""
    result = []

    # Dạng điền dấu (<, >, =)
    if "Điền dấu" in problem and "..." in problem:
        parts = problem.split(":", 1)
        desc = parts[0] + ":"
        result.append(make_static(desc.strip() + " "))

        exprs = parts[1].split("...")
        left, right = exprs[0].strip(), exprs[1].strip()

        result.append(make_operation_list("leftExp", left))
        result.append(make_static(" ... "))   # Giữ lại dấu ...
        result.append(make_compare("cmp"))   # Enum < > =
        result.append(make_static(" "))      # Cách ra 1 khoảng
        result.append(make_operation_list("rightExp", right))
        return result

    # Các dạng khác (cũ)
    end_sign = detect_end_sign(problem)
    if ":" in problem:
        parts = problem.split(":", 1)
        desc = parts[0] + ":"
        result.append(make_static(desc.strip() + " "))

        if len(parts) > 1:
            expressions = parts[1].split(",")
            for idx, exp in enumerate(expressions):
                exp = exp.strip()
                exp = re.sub(r"(= _|= \?|=|\.?)$", "", exp).strip()
                symbol = f"exp{idx+1}"
                result.append(make_operation_list(symbol, exp))
                if end_sign:
                    result.append(make_static(f" {end_sign}"))
                if idx < len(expressions) - 1:
                    result.append(make_static(", "))
            if problem.strip().endswith("."):
                result.append(make_static("."))
    else:
        result.append(make_static(problem))

    return result


def render_answer_json(problem: str):
    """Sinh ra JSON câu trả lời"""
    # Dạng điền dấu
    if "Điền dấu" in problem and "..." in problem:
        parts = problem.split(":", 1)
        exprs = parts[1].split("...")
        left, right = exprs[0].strip(), exprs[1].strip()

        def expr_to_formula(exp):
            numbers = re.findall(r"\d+", exp)
            ops = re.findall(r"[+\-]", exp)
            tokens, data_counter = [], 1
            for i, num in enumerate(numbers):
                tokens.append(f"{{data{data_counter}}}")
                data_counter += 1
                if i < len(ops):
                    tokens.append(ops[i])
            return "(" + " ".join(tokens) + ")"

        return {
            "type": "compareTwoFormula",
            "left": expr_to_formula(left),
            "right": expr_to_formula(right),
            "validation": {"allowed": ["<", ">", "="]}
        }

    # Các dạng khác (cũ)
    formula_parts = []
    data_counter = 1

    if ":" in problem:
        parts = problem.split(":", 1)
        if len(parts) > 1:
            expressions = parts[1].split(",")
            for exp in expressions:
                exp = exp.strip()
                exp = re.sub(r"(= _|= \?|=|\.?)$", "", exp).strip()
                numbers = re.findall(r"\d+", exp)
                ops = re.findall(r"[+\-]", exp)

                tokens = []
                for i, num in enumerate(numbers):
                    tokens.append(f"{{data{data_counter}}}")
                    data_counter += 1
                    if i < len(ops):
                        tokens.append(ops[i])
                formula_parts.append("(" + " ".join(tokens) + ")")

    return {
        "type": "calculateByFormula",
        "formula": ", ".join(formula_parts),
        "validation": {"minValue": 0, "maxValue": 1000}
    }

if __name__ == "__main__":
    problem = "Đặt tính rồi tính: 26 + 29, 45 + 38, 41 - 27, 60 - 16 "

    question_json = render_problem_to_json(problem)
    answer_json = render_answer_json(problem)

    print("Question JSON:")
    print(json.dumps(question_json, indent=2, ensure_ascii=False))
    print("\nAnswer JSON:")
    print(json.dumps(answer_json, indent=2, ensure_ascii=False))
