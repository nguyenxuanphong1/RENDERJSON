import json, re, copy, random
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials

# --- ENUM MAP ---
ENUM_MAP = {
    "measurementUnit1": ["mm", "cm", "dm", "m", "km"],
    "weekDay": ["Chủ nhật", "Thứ hai", "Thứ ba", "Thứ tư", "Thứ năm", "Thứ sáu", "Thứ bảy"],
    "numbersWrittenInWords": [
        "Hai mươi Mốt","Hai mươi năm","Ba mươi bảy","Bốn mươi chín","Năm mươi tám",
        "Sáu mươi bảy","Bảy mươi","Tám mươi hai","Chín mươi chín","Ba mươi sáu",
        "Mười một","Mười hai","Mười ba","Mười bốn","Mười lăm","Mười sáu","Mười bảy","Mười tám","Mười chín",
        "Hai mươi","Hai mươi tám","Hai mươi hai","Chín mươi tám","Chín mươi chín"
    ],
    "operationAddSubOnly": ["+", "-"],
    "largestSmallest": ["bé nhất", "lớn nhất"],
    "calculationName": ["tổng", "hiệu"],
    "beforeAndAfter": ["liền trước", "liền sau"],
    "humanNameVietnamese1": ["Uyên", "An", "Hùng"],
    "humanNameVietnamese2": ["Ánh", "Linh", "Nam"],
    "humanNameVietnamese3": ["Bảo", "Quỳnh", "Minh"],
}

# --- HELPERS ---
def static(v): return {"type":"string","get":"static","parameter":{"value":v}}
def enum(name,s): return {"type":"string","get":"randomFromEnum","parameter":{"enum":name,"symbol":s}}
def number(sym, minv=0, maxv=100): return {
    "type":"number","get":"getARandomNumber",
    "parameter":{"type":"integer","get":"randomNumberInteger","min":minv,"max":maxv,"symbol":sym}
}
def copy_from(i): return {"type":"string","get":"copyFrom","parameter":{"index":i}}

# --- CORE FUNCTION ---
def render_problem_to_json_with_answer(problem: str):
    result, symbol_map, idx = [], {}, 1
    all_enum = sum(ENUM_MAP.values(), [])
    enum_pat = "|".join(rf"\b{re.escape(val)}\b" for val in all_enum)

    # Regex: số, enum, ... hoặc giữ nguyên cụm còn lại
    pattern = rf"(\d+|\.{{3}}|{enum_pat})"

    tokens = [t for t in re.split(pattern, problem) if t]

    buf = ""

    def flush():
        nonlocal buf
        if buf:
            # gộp static
            if result and result[-1]["get"] == "static":
                result[-1]["parameter"]["value"] += buf
            else:
                result.append(static(buf))
            buf = ""

    for token in tokens:
        if token.isdigit():  # số
            flush()
            result.append(number(f"data{idx}"))
            idx += 1

        elif token in all_enum:  # enum
            flush()
            if token in symbol_map:
                result.append(copy_from(symbol_map[token]))
            else:
                for key, vals in ENUM_MAP.items():
                    if token in vals:
                        result.append(enum(key, f"data{idx}"))
                        symbol_map[token] = idx
                        idx += 1
                        break

        elif token == "...":  # dấu ...
            buf += "... "

        else:  # đoạn text tĩnh
            buf += token

    flush()

    # công thức giả (cứ ghép data1, data2, ...)
    formula = "(" + " ".join(f"data{i}" for i in range(1, idx)) + ")"
    answer = {
        "type": "calculateByFormula",
        "formula": formula,
        "validation": {"minValue": 0, "maxValue": 1000}
    }
    return result, answer



# --- PROCESS SHEET ---
def process_google_sheet(sheet_id: str, gid: str, ids: list, creds_file: str):
    SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
    creds = Credentials.from_service_account_file(creds_file, scopes=SCOPES)
    client = gspread.authorize(creds)

    print("🔑 Using service account:", creds.service_account_email)

    spreadsheet = client.open_by_key(sheet_id)
    worksheet = None
    for ws in spreadsheet.worksheets():
        if str(ws.id) == str(gid):
            worksheet = ws
            break
    if worksheet is None:
        print(f"❌ Không tìm thấy worksheet với gid={gid}")
        return

    print("📄 Opened worksheet:", worksheet.title)

    data = worksheet.get_all_records()
    df = pd.DataFrame(data)
    print(f"📥 Loaded {len(df)} rows from sheet (gid={gid})")
    print("📌 Columns:", df.columns.tolist())

    def find_col(keyword):
        for col in df.columns:
            if keyword.lower() == col.lower():
                return col
        return None

    id_col = find_col("id")
    prob_col = find_col("problemName")
    config_col = find_col("config")
    ans_col = find_col("answer")

    header = worksheet.row_values(1)
    col_map = {name: idx+1 for idx, name in enumerate(header)}
    print("🔎 Column map:", col_map)

    for i, row in df.iterrows():
        row_id = str(row[id_col]).strip()
        if row_id not in [str(x) for x in ids]:
            continue
        p = str(row[prob_col]).strip()
        if not p or p.lower() == "nan":
            continue

        tpl, ans = render_problem_to_json_with_answer(p)

        row_index = i + 2
        print(f"➡️ Updating row {row_index}, id={row_id}")
        print(f"   config_col={config_col} → col={col_map[config_col]}")
        print(f"   ans_col={ans_col} → col={col_map[ans_col]}")

        try:
            worksheet.update_cell(row_index, col_map[config_col],
                json.dumps(tpl, ensure_ascii=False, indent=3))
            worksheet.update_cell(row_index, col_map[ans_col],
                json.dumps(ans, ensure_ascii=False, indent=3))
            print(f"✔️ Updated row {row_index} (id={row_id})")
        except Exception as e:
            print(f"❌ Error updating row {row_index}: {e}")

    print("✅ Done.")

# --- MAIN ---
if __name__ == "__main__":
    sheet_id = "1InrsBKLeVV8nZ4V3QtTCRru4I3nQOrdEtTr-2Y3jh3Q"
    gid = "1859833966"
    creds_file = "./service_account.json"

    # Nhập id từ bàn phím, cách nhau bởi dấu phẩy
    ids_input = input("Nhập id cần xử lý (cách nhau bằng dấu phẩy): ").strip()
    ids_to_process = [x.strip() for x in ids_input.split(",") if x.strip()]

    process_google_sheet(sheet_id, gid, ids_to_process, creds_file)

