import gspread
import pandas as pd
import smtplib
import requests
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ─────────────────────────────────────────────
#  CONFIGURATION
# ─────────────────────────────────────────────
GOOGLE_CREDS_JSON = r"service_account.json"   # <-- update if needed

SPREADSHEET_NAME = "VM Dashboard"
WORKSHEET_NAME   = "StockLevelV2"

SMTP_SERVER     = "smtp.gmail.com"
SMTP_PORT       = 587
SENDER_EMAIL    = "mohan.w@printo.in"
SENDER_PASSWORD = ""          # <-- Gmail App Password

RECIPIENT_EMAILS = [
    "","","",""
]

GOOGLE_CHAT_WEBHOOK_URL = ("")  #<---- google chat webhook link

# ─────────────────────────────────────────────
#  KEY PHRASE — any remark containing this
#  string (case-insensitive) will be included,
#  even if extra words appear before/after it.
# ─────────────────────────────────────────────
DISCONTINUE_PHRASE = "will be discontinued later"


# ─────────────────────────────────────────────
#  GOOGLE CHAT
# ─────────────────────────────────────────────
def send_google_chat_message(webhook_url, low_stock_df, report_time,
                              material_col, stock_col):
    try:
        if not low_stock_df.empty:
            message  = '*📦 Stock Alert For "Will be Discontinue later"*\n'
            message += f"*Report Date:* {report_date}\n\n"########
            message += "Inventory levels for future orders are below 10% of the required stock. Please take immediate action.*:\n\n"

            for idx, (_, row) in enumerate(low_stock_df.iterrows(), start=1):
                stock_value = (
                    int(row[stock_col])
                    if float(row[stock_col]).is_integer()
                    else row[stock_col]
                )
                message += (
                    f"*{idx}. {row[material_col]}*\n"
                    f"Available Stock: {stock_value}\n\n"
                )
        else:
            message = (
                '*📦 Stock Alert For "Will be Discontinue Later"*\n'
                f"*Report Date:* {report_date}\n\n"
                "✅ No materials matched the criteria today."
            )

        response = requests.post(webhook_url, json={"text": message})
        if response.status_code == 200:
            print("✅ Google Chat message sent successfully!")
        else:
            print(f"❌ Failed to send Google Chat message: "
                  f"{response.status_code}, {response.text}")
    except Exception as e:
        print(f"❌ Error sending Google Chat message: {e}")


# ─────────────────────────────────────────────
#  CONNECT TO GOOGLE SHEET
# ─────────────────────────────────────────────
try:
    gc        = gspread.service_account(filename=GOOGLE_CREDS_JSON)
    sh        = gc.open(SPREADSHEET_NAME)
    worksheet = sh.worksheet(WORKSHEET_NAME)
    print("✅ Connected to Google Sheet successfully!")
except Exception as e:
    print(f"❌ Failed to connect to Google Sheet: {e}")
    raise

# ─────────────────────────────────────────────
#  FETCH ALL DATA — IGNORES ANY SHEET FILTERS
# ─────────────────────────────────────────────
try:
    data = worksheet.get("A1:ZZ10000")
    print(f"✅ Fetched {len(data)} rows from sheet (filters ignored).")
except Exception as e:
    print(f"❌ Failed to fetch sheet data: {e}")
    raise

if not data or len(data) < 2:
    print("⚠️ No data found in sheet.")
    exit()

# ─────────────────────────────────────────────
#  NORMALIZE ROW LENGTHS
#  Header and data rows may have different column
#  counts. Pad short rows, trim long rows so
#  pandas doesn't throw a mismatch error.
# ─────────────────────────────────────────────
headers  = data[0]
num_cols = len(headers)
print(f"✅ Header has {num_cols} columns.")

rows = []
for row in data[1:]:
    if len(row) < num_cols:
        row = row + [""] * (num_cols - len(row))   # pad missing columns
    elif len(row) > num_cols:
        row = row[:num_cols]                        # trim extra columns
    rows.append(row)

# ─────────────────────────────────────────────
#  BUILD DATAFRAME
# ─────────────────────────────────────────────
df = pd.DataFrame(rows, columns=headers)
df.columns = [str(col).strip() for col in df.columns]

print("✅ Columns found in Google Sheet:")
print(df.columns.tolist())

if len(df.columns) <= 26:
    raise Exception(
        "❌ Sheet does not have enough columns. "
        "AA column (27th column) is missing."
    )

MATERIAL_COL    = df.columns[6]    # Column G
STOCK_COL       = df.columns[7]    # Column H
CONSUMPTION_COL = df.columns[15]   # Column P
REMARK_COL      = df.columns[26]   # Column AA

df[STOCK_COL]       = pd.to_numeric(df[STOCK_COL],       errors='coerce').fillna(0)
df[CONSUMPTION_COL] = pd.to_numeric(df[CONSUMPTION_COL], errors='coerce').fillna(0)
df[REMARK_COL]      = df[REMARK_COL].astype(str).str.strip()

df["LOW_STOCK_THRESHOLD"] = df[CONSUMPTION_COL] * 0.10

# ─────────────────────────────────────────────
#  FUZZY REMARK FILTER
#  Matches ANY remark containing the key phrase
#  regardless of surrounding words. Case-insensitive.
# ─────────────────────────────────────────────
remark_mask = df[REMARK_COL].str.contains(
    DISCONTINUE_PHRASE,
    case=False,
    na=False
)

low_stock_df = df[
    (df[STOCK_COL] < df["LOW_STOCK_THRESHOLD"]) &
    remark_mask
].copy()

print(f"✅ Found {len(low_stock_df)} low stock items matching criteria.")

# ─────────────────────────────────────────────
#  BUILD EMAIL
# ─────────────────────────────────────────────
report_time = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
report_date = datetime.now().strftime("%d-%m-%Y")
subject     = f'Stock Alert For "Will be Discontinue later" - {report_date}'

if not low_stock_df.empty:
    rows_html = ""
    for idx, (_, row) in enumerate(low_stock_df.iterrows(), start=1):
        stock_value = (
            int(row[STOCK_COL])
            if float(row[STOCK_COL]).is_integer()
            else row[STOCK_COL]
        )
        rows_html += f"""
            <tr>
                <td style="text-align:center;">{idx}</td>
                <td>{row[MATERIAL_COL]}</td>
                <td style="text-align:center;">{stock_value}</td>
            </tr>"""

    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2>📦 Stock alert for "Will be discontinue later"</h2>
        <p><b>Report Date:</b> {report_date}</p>
        <p>Inventory levels for future orders are below 10% of the required stock. Please take immediate action.*:</p>
        <table border="1" cellpadding="8" cellspacing="0"
               style="border-collapse:collapse; width:100%;">
            <tr style="background-color:#f2f2f2;">
                <th style="text-align:center;">No.</th>
                <th style="text-align:left;">Material Description</th>
                <th style="text-align:center;">Available Stock</th>
            </tr>
            {rows_html}
        </table>
        <br>
        <p>Regards,<br>Automated Stock Monitoring System</p>
    </body>
    </html>"""
else:
    html = f"""
    <html>
    <body style="font-family: Arial, sans-serif;">
        <h2>📦 Stock Alert For "Will be Discontinue later" </h2>
        <p><b>Report Date:</b> {report_date}</p>
        <p>✅ No materials matched the criteria today.</p>
        <p>Regards,<br>Automated Stock Monitoring System</p>
    </body>
    </html>"""

# ─────────────────────────────────────────────
#  SEND EMAIL
# ─────────────────────────────────────────────
msg            = MIMEMultipart("alternative")
msg["Subject"] = subject
msg["From"]    = SENDER_EMAIL
msg["To"]      = ", ".join(RECIPIENT_EMAILS)
msg.attach(MIMEText(html, "html"))

try:
    server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
    server.starttls()
    server.login(SENDER_EMAIL, SENDER_PASSWORD)
    server.sendmail(SENDER_EMAIL, RECIPIENT_EMAILS, msg.as_string())
    server.quit()
    print("✅ Stock Alert For Will be Discontinue email sent successfully!")
except Exception as e:
    print(f"❌ Failed to send email: {e}")

# ─────────────────────────────────────────────
#  SEND GOOGLE CHAT MESSAGE
# ─────────────────────────────────────────────
send_google_chat_message(
    GOOGLE_CHAT_WEBHOOK_URL,
    low_stock_df,
    report_time,
    MATERIAL_COL,
    STOCK_COL,
)

# Befor this we have to setup the google service account and we have to turn on the 2-step verification  and then we have download JSON file 