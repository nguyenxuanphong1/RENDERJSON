import json, re, copy, random

# Enum map
ENUM_MAP = {
    "measurementUnit1": ["mm", "cm", "dm", "m", "km"],
    "weekDay": ["Chủ nhật", "Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy"],
    "numbersWrittenInWords": ["Hai mươi Mốt","Hai mươi năm","Ba mươi bảy","Bốn mươi chín","Năm mươi tám",
        "Sáu mươi bảy","Bảy mươi","Tám mươi hai","Chín mươi chín","Ba mươi sáu",
        "Mười một","Mười hai","Mười ba","Mười bốn","Mười lăm","Mười sáu","Mười bảy",
        "Mười tám","Mười chín","Hai mươi","Hai mươi tám","Hai mươi hai","Chín mươi tám","Chín mươi chín"],
    "humanNameVietnamese1": ["Uyên", "An", "Hùng"],
    "humanNameVietnamese2": ["Ánh", "Linh", "Nam"],
    "humanNameVietnamese3": ["Bảo", "Quỳnh", "Minh"],
    "operationAddSubOnly": ["+", "-"],
    "largestSmallest": ["bé nhất", "lớn nhất"],
    "calculationName": ["tổng", "hiệu"],
    "beforeAndAfter": ["liền trước", "liền sau"]
}

# Factory helpers
def static(v): return {"type":"string","get":"static","parameter":{"value":v}}
def enum(name,s): return {"type":"string","get":"randomFromEnum","parameter":{"enum":name,"symbol":s}}
def number(s,minv=0,maxv=100): return {"type":"number","get":"getARandomNumber",
    "parameter":{"type":"integer","get":"randomNumberInteger","min":minv,"max":maxv,"symbol":s}}
def copy_from(i): return {"type":"string","get":"copyFrom","parameter":{"index":i}}

# Parse problem to JSON
def render_problem_to_json_with_answer(problem:str):
    result, symbol_map, buffer, idx = [], {}, "", 1
    all_vals = sum(ENUM_MAP.values(), [])
    enum_pat = "|".join([r"\b"+re.escape(x)+r"\b" for x in all_vals])
    pattern = r"(\d+[a-zA-Z]+|\d+(?=[^\d]|$)|\.{3}|"+enum_pat+r")"

    def flush():
        nonlocal buffer
        if buffer.strip():
            if result and result[-1]["get"]=="static": result[-1]["parameter"]["value"]+=buffer
            else: result.append(static(buffer))
            buffer=""

    for part in [p.strip() for p in re.split(pattern,problem) if p]:
        if re.match(r"^(\d+)([a-zA-Z]+)$",part):   # số+đơn vị (5dm)
            flush(); num,unit=re.match(r"^(\d+)([a-zA-Z]+)$",part).groups()
            result.append(number(f"data{idx}")); idx+=1
            result.append(enum("measurementUnit1",f"data{idx}") if unit in ENUM_MAP["measurementUnit1"] else static(unit+" "))
            if unit in ENUM_MAP["measurementUnit1"]: idx+=1
        elif part in all_vals:                     # enum value
            flush()
            if part in symbol_map: result.append(copy_from(symbol_map[part]))
            else:
                for k,v in ENUM_MAP.items():
                    if part in v: result.append(enum(k,f"data{idx}")); symbol_map[part]=idx; idx+=1; break
        elif part.isdigit(): flush(); result.append(number(f"data{idx}")); idx+=1
        elif part=="...": buffer+="... "
        else: buffer+=part+" "
    flush()

    formula="("+" ".join([f"data{i}" for i in range(1,idx)])+")"
    answer={"type":"calculateByFormula","formula":formula,"validation":{"minValue":0,"maxValue":1000}}
    return result,answer

# Generate problems
def generate_problems_from_json_template(tpl,n=3):
    problems=[]
    for _ in range(n):
        inst,values=copy.deepcopy(tpl),{}
        for it in inst:
            g=it["get"]
            if g=="randomFromEnum":
                v=random.choice(ENUM_MAP[it["parameter"]["enum"]])
                it["parameter"]["value"]=v; values[it["parameter"]["symbol"]]=v
            elif g=="getARandomNumber":
                p=it["parameter"]; v=random.randint(p.get("min",0),p.get("max",100))
                it["parameter"]["value"]=v; values[p["symbol"]]=v
            elif g=="copyFrom":
                it["parameter"]["value"]=values.get(f"data{it['parameter']['index']}","")
        problems.append(" ".join(str(it["parameter"].get("value","")) for it in inst))
    return problems

# Test
if __name__=="__main__":
    text="Chọn số hoặc chữ thích hợp vào chỗ chấm: Chín mươi tám: ...; 79 : ..."
    tpl,ans=render_problem_to_json_with_answer(text)
    print("JSON Template:",json.dumps(tpl,indent=2,ensure_ascii=False))
    for i,p in enumerate(generate_problems_from_json_template(tpl,3),1):
        print(f"\n--- Bài toán {i} ---\n{p}")
    print("\nAnswer JSON:",json.dumps(ans,indent=2,ensure_ascii=False))
