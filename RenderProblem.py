import random
import json
import operator

# Enum các phép tính
ENUM_MAP = {
    "measurementUnit1": ["cm", "dm", "mm"],
    "weekDay": ["Chủ nhật", "Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy"],
    "numbersWrittenInWords": [
        "Hai mươi Mốt", "Hai mươi năm", "Ba mươi bảy", "Bốn mươi chín", "Năm mươi tám",
        "Sáu mươi bảy", "Bảy mươi", "Tám mươi hai", "Chín mươi chín", "Ba mươi sáu",
        "Mười một", "Mười hai", "Mười ba", "Mười bốn", "Mười lăm",
        "Mười sáu", "Mười bảy", "Mười tám", "Mười chín", "Hai mươi",
        "Hai mươi tám", "Hai mươi hai", "Chín mươi tám", "Chín mươi chín"
    ],
    "humanNameVietnamese1": ["Uyên", "An", "Hùng"],
    "humanNameVietnamese2": ["Ánh", "Linh", "Nam"],
    "humanNameVietnamese3": ["Bảo", "Quỳnh", "Minh"],
    "operationAddSubOnly": ["+", "-"],
    "largestSmallest": ["bé nhất", "lớn nhất"],
    "calculationName": ["tổng", "hiệu"],
    "beforeAndAfter": ["liền trước", "liền sau"]
}

# JSON cấu hình bài toán
json_config = [
   {
      "type": "string",
      "get": "static",
      "parameter": {
         "value": "Tổ em trồng được "
      }
   },
   {
      "type": "number",
      "get": "getARandomNumber",
      "parameter": {
         "type": "integer",
         "get": "randomNumberInteger",
         "min": 0,
         "max": 100,
         "symbol": "data1"
      }
   },
   {
      "type": "string",
      "get": "static",
      "parameter": {
         "value": " cây. Tổ bạn trồng được nhiều hơn tổ em "
      }
   },
   {
      "type": "number",
      "get": "getARandomNumber",
      "parameter": {
         "type": "integer",
         "get": "randomNumberInteger",
         "min": 0,
         "max": 100,
         "symbol": "data2"
      }
   },
   {
      "type": "string",
      "get": "static",
      "parameter": {
         "value": " cây. Tổ bạn trồng\nđược số cây là:"
      }
   }
]

# JSON công thức đáp án
answer_json_template = {}

OP_MAP = {"+": operator.add, "-": operator.sub}

def render_problem_and_calculate(json_config, answer_template=None):
    problem_text = ""
    symbols = {}

    for idx, item in enumerate(json_config):
        if item.get("get") == "randomFromEnum":
            symbol = item["parameter"]["symbol"]
            enum_name = item["parameter"]["enum"]
            symbols[symbol] = random.choice(ENUM_MAP[enum_name])
            problem_text += symbols[symbol]

        elif item["type"] == "number":
            symbol = item["parameter"]["symbol"]
            symbols[symbol] = random.randint(item["parameter"]["min"], item["parameter"]["max"])
            problem_text += str(symbols[symbol])

        elif item.get("get") == "static":
            problem_text += item["parameter"]["value"]

        elif item.get("get") == "copyFrom":
            index = item["parameter"]["index"]
            ref_item = json_config[index]
            if ref_item.get("get") == "randomFromEnum" or ref_item["type"] == "number":
                symbol = ref_item["parameter"]["symbol"]
                problem_text += str(symbols.get(symbol, ""))
            elif ref_item.get("get") == "static":
                problem_text += ref_item["parameter"]["value"]

    # xử lý answer_template như cũ
    calculated_answers = []
    if answer_template and "formula" in answer_template:
        formula = answer_template["formula"]
        exprs = formula.replace("(", "").replace(")", "").split(",")
        for expr in exprs:
            tokens = expr.strip().split()
            if len(tokens) != 3:
                continue
            op_token, num1_token, num2_token = tokens
            op_value = symbols.get(op_token)
            if op_value not in OP_MAP:
                continue
            num1 = symbols.get(num1_token, 0)
            num2 = symbols.get(num2_token, 0)
            calculated_answers.append(OP_MAP[op_value](num1, num2))

    return problem_text, calculated_answers


if __name__ == "__main__":
    problem, answers = render_problem_and_calculate(json_config, answer_json_template)
    print("Problem:")
    print(problem)
    print("\nAnswer:")
    print(answers)
