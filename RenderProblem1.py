import random
import operator

# Enum cho phép toán
ENUM_MAP = {
    "operationAddSubOnly": ["+", "-"]
}

# Map phép toán sang hàm thực thi
OP_MAP = {"+": operator.add, "-": operator.sub}

def generate_operation_list(config):
    """Sinh ra một biểu thức toán học + kết quả theo config operationList"""
    num_count = random.randint(config["numberCount"]["min"], config["numberCount"]["max"])
    min_v = config["numberConfig"]["min"]
    max_v = config["numberConfig"]["max"]

    numbers = [random.randint(min_v, max_v) for _ in range(num_count)]
    operations = [random.choice(ENUM_MAP[config["operationConfig"]["parameter"]["enum"]]) for _ in range(num_count - 1)]

    # Render biểu thức thành chuỗi
    exp_text = str(numbers[0])
    result = numbers[0]
    for op, num in zip(operations, numbers[1:]):
        exp_text += f" {op} {num}"
        result = OP_MAP[op](result, num)

    return exp_text, result


def render_problem_and_answers(json_config):
    problem_text = ""
    answers = []

    for item in json_config:
        if item["get"] == "static":
            problem_text += item["parameter"]["value"]

        elif item["get"] == "getOperationList":
            exp_text, result = generate_operation_list(item["parameter"])
            problem_text += exp_text
            answers.append(result)

    return problem_text, answers


# ================== TEST ================== #
if __name__ == "__main__":
    # JSON bạn đưa vào
    json_data = [
        {"type": "string", "get": "static", "parameter": {"value": "Kết quả tính "}},
        
        {"type": "operationList", "get": "getOperationList", "parameter": {
            "numberCount": {"type": "integer", "get": "randomNumberInteger", "min": 2, "max": 3}, 
            "numberConfig": {"type": "integer", "get": "randomNumberInteger", "min": 10, "max": 100}, 
            "operationConfig": {"type": "string", "get": "randomFromEnum", "parameter": {"enum": "operationAddSubOnly"}},
            "symbol": "exp1"
        }},
        
        {"type": "string", "get": "static", "parameter": {"value": " là : "}},
    ]

    problem, answers = render_problem_and_answers(json_data)
    print("Problem:")
    print(problem)
    print("\nAnswers:")
    print(answers)
