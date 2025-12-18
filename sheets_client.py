import os
from typing import Optional

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.file",
]

def _clean(val: Optional[str]) -> Optional[str]:
    if val is None:
        return None
    s = str(val).strip().strip("'").strip('"')
    return s if s else None

def _get_credentials_from_env() -> Credentials:
    path = _clean(os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON"))
    if not path or not os.path.exists(path):
        raise FileNotFoundError("Missing GOOGLE_SERVICE_ACCOUNT_JSON or file not found.")
    return Credentials.from_service_account_file(path, scopes=SCOPES)

def get_client() -> gspread.Client:
    creds = _get_credentials_from_env()
    return gspread.authorize(creds)

def open_spreadsheet(spreadsheet_id: Optional[str] = None, name: Optional[str] = None) -> gspread.Spreadsheet:
    client = get_client()
    sid = _clean(spreadsheet_id) or _clean(os.getenv("SPREADSHEET_ID"))
    sname = _clean(name) or _clean(os.getenv("SPREADSHEET_NAME"))
    if sid:
        return client.open_by_key(sid)
    if sname:
        return client.open(sname)
    raise ValueError("Provide SPREADSHEET_ID or SPREADSHEET_NAME (env or argument).")

def upsert_worksheet(spreadsheet: gspread.Spreadsheet, title: str, rows: int = 1000, cols: int = 26) -> gspread.Worksheet:
    try:
        return spreadsheet.worksheet(title)
    except gspread.WorksheetNotFound:
        return spreadsheet.add_worksheet(title=title, rows=str(rows), cols=str(cols))

def write_dataframe(spreadsheet: gspread.Spreadsheet, sheet_title: str, df) -> None:
    ws = upsert_worksheet(spreadsheet, sheet_title, rows=max(len(df) + 10, 100), cols=max(len(df.columns) + 2, 10))
    ws.clear()
    values = [list(df.columns)] + df.fillna("").astype(str).values.tolist()
    ws.update(values)
    try:
        ws.freeze(rows=1)
    except Exception:
        pass