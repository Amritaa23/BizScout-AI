"""CSV import with per-row validation and meaningful error messages."""
import csv
import io

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..models import Business
from ..schemas.business import BusinessCreate

REQUIRED_COLUMNS = ["name", "industry"]
OPTIONAL_COLUMNS = [
    "description", "products_offered", "services_offered", "needs", "requirements", "city", "state",
    "country", "business_size", "years_operating", "annual_revenue_lakhs", "website", "contact_email",
    "contact_phone",
]
ALIASES = {
    "business_name": "name", "company": "name", "company_name": "name",
    "sector": "industry", "products": "products_offered", "services": "services_offered",
    "size": "business_size", "years": "years_operating", "revenue": "annual_revenue_lakhs",
    "email": "contact_email", "phone": "contact_phone",
}
MAX_BYTES = 5 * 1024 * 1024
MAX_ROWS = 5000


class CSVError(Exception):
    pass


def _coerce(field: str, value: str):
    value = (value or "").strip()
    if field == "years_operating":
        if value == "":
            return 0
        try:
            return int(float(value))
        except ValueError:
            raise ValueError("years_operating must be a whole number")
    if field == "annual_revenue_lakhs":
        if value == "":
            return 0.0
        try:
            return float(value)
        except ValueError:
            raise ValueError("annual_revenue_lakhs must be a number")
    if field == "business_size" and value == "":
        return "small"
    if field == "country" and value == "":
        return "India"
    return value


def _format_errors(exc: ValidationError) -> list[str]:
    msgs = []
    for e in exc.errors():
        loc = ".".join(str(x) for x in e["loc"]) or "row"
        msg = e["msg"].replace("Value error, ", "")
        msgs.append(f"{loc}: {msg}")
    return msgs


def parse_csv(content: bytes) -> list[dict]:
    """Return the CSV as a list of row dicts (standard-library csv; no pandas needed)."""
    if not content:
        raise CSVError("The uploaded file is empty.")
    if len(content) > MAX_BYTES:
        raise CSVError("File is larger than 5 MB.")
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise CSVError("File must be UTF-8 encoded CSV.")
    try:
        reader = csv.reader(io.StringIO(text))
        header = next(reader, None)
        if not header:
            raise CSVError("The uploaded file is empty.")
        cols = [ALIASES.get(c.strip().lower().replace(" ", "_"), c.strip().lower().replace(" ", "_")) for c in header]
        rows = []
        for r in reader:
            if not any(cell.strip() for cell in r):
                continue  # skip blank lines
            r = (r + [""] * len(cols))[: len(cols)]
            rows.append(dict(zip(cols, r)))
    except csv.Error as exc:
        raise CSVError(f"Could not parse CSV: {exc}")
    missing = [c for c in REQUIRED_COLUMNS if c not in cols]
    if missing:
        raise CSVError(f"Missing required column(s): {', '.join(missing)}. Expected columns: "
                       f"{', '.join(REQUIRED_COLUMNS + OPTIONAL_COLUMNS)}")
    if len(rows) == 0:
        raise CSVError("CSV has a header but no data rows.")
    if len(rows) > MAX_ROWS:
        raise CSVError(f"CSV has {len(rows)} rows; the maximum is {MAX_ROWS}.")
    return rows


def import_businesses(db: Session, content: bytes) -> dict:
    rows = parse_csv(content)
    existing = {
        (n.lower(), (c or "").lower())
        for n, c in db.execute(select(Business.name, Business.city)).all()
    }
    seen: set[tuple[str, str]] = set()
    valid: list[BusinessCreate] = []
    invalid: list[dict] = []

    for idx, row in enumerate(rows, start=2):  # row 1 is header
        errors: list[str] = []
        data: dict = {}
        for col in REQUIRED_COLUMNS + OPTIONAL_COLUMNS:
            if col in row:
                try:
                    data[col] = _coerce(col, row[col])
                except ValueError as exc:
                    errors.append(str(exc))
        if not errors:
            try:
                biz = BusinessCreate(**data)
            except ValidationError as exc:
                errors += _format_errors(exc)
            else:
                key = (biz.name.lower(), biz.city.lower())
                if key in existing:
                    errors.append(f"name: '{biz.name}' in '{biz.city}' already exists in the database")
                elif key in seen:
                    errors.append(f"name: '{biz.name}' in '{biz.city}' is duplicated within this file")
                else:
                    seen.add(key)
                    valid.append(biz)
        if errors:
            invalid.append({"row": idx, "errors": errors, "data": {k: v for k, v in row.items() if k}})

    for biz in valid:
        db.add(Business(**biz.model_dump()))
    db.commit()
    return {
        "total_rows": len(rows),
        "imported": len(valid),
        "skipped": len(invalid),
        "invalid_rows": invalid,
    }


def business_count(db: Session) -> int:
    return db.scalar(select(func.count(Business.id))) or 0