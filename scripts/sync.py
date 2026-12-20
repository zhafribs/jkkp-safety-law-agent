#!/usr/bin/env python3
"""Download law and guidance, extract text snapshots, and write the manifest."""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import ssl
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache" / "sources"
SOURCES = ROOT / "sources"
TEXT = SOURCES / "text"
MANIFEST = SOURCES / "manifest.json"
EXTRA = Path(__file__).resolve().parent / "extra_sources.json"

UA = "jkkp-safety-law-agent/1.0 (public source sync)"
DOC_EXT = (".pdf", ".xls", ".xlsx", ".doc", ".docx", ".zip")
INSECURE_HOSTS = {"www.bomba.gov.my", "www.doe.gov.my"}

# JKKP pages are crawled live. Other agencies are curated in extra_sources.json.
JKKP_PAGES = [
    ("https://dosh.gov.my/en/perundangan/akta/akta-2/", "law", "Act", "in_force"),
    ("https://dosh.gov.my/en/akta-yang-telah-dimansuhkan/", "law", "Repealed Act", "repealed"),
    (
        "https://dosh.gov.my/en/perundangan/peraturan/peraturan-di-bawah-akta-keselamatan-dan-kesihatan-pekerjaan-1994-akta-514/",
        "law",
        "Regulations (Act 514)",
        "in_force",
    ),
    (
        "https://dosh.gov.my/en/perundangan/peraturan/peraturan-di-bawah-akta-petroleum-langkah-langkah-keselamatan-1984-akta-302/",
        "law",
        "Regulations (Act 302)",
        "in_force",
    ),
    (
        "https://dosh.gov.my/en/perundangan/peraturan/peraturan-di-bawah-akta-pekerja-gig-2025-akta-872/",
        "law",
        "Regulations (Act 872)",
        "in_force",
    ),
    (
        "https://dosh.gov.my/en/perundangan/peraturan/peraturan-yang-telah-dimansuhkan/",
        "law",
        "Revoked Regulations",
        "revoked",
    ),
    (
        "https://dosh.gov.my/en/perundangan/perintah/keselamatan-dan-kesihatan-pekerjaan/",
        "law",
        "Order",
        "in_force",
    ),
    (
        "https://dosh.gov.my/en/perundangan/perintah/perintah-yang-telah-dimansuhkan/",
        "law",
        "Revoked Order",
        "revoked",
    ),
    ("https://dosh.gov.my/en/higien-industri-tataamalan/", "code", "Code of Practice (Industrial Hygiene)", "current"),
    ("https://dosh.gov.my/en/pengangkutan/", "code", "Code of Practice (Transportation)", "current"),
    (
        "https://dosh.gov.my/en/perundangan/tataamalan/pengurusan-kimia-tataamalan/",
        "code",
        "Code of Practice (Chemical Management)",
        "current",
    ),
    (
        "https://dosh.gov.my/en/perundangan/tataamalan/keselamatan-petroleum/",
        "code",
        "Code of Practice (Petroleum Safety)",
        "current",
    ),
    (
        "https://dosh.gov.my/en/binaan-bangunan-kerja-kerja-kejuteraan/",
        "guideline",
        "Guidelines (Building Construction & Engineering Works)",
        "current",
    ),
    ("https://dosh.gov.my/en/ergonomik/", "guideline", "Guidelines (Ergonomics)", "current"),
    ("https://dosh.gov.my/en/higien-industri-garis-panduan/", "guideline", "Guidelines (Industrial Hygiene)", "current"),
    ("https://dosh.gov.my/en/hirac/", "guideline", "Guidelines (Risk Assessment)", "current"),
    (
        "https://dosh.gov.my/en/keselamatan-industri-garis-panduan/",
        "guideline",
        "Guidelines (Industrial Safety)",
        "current",
    ),
    ("https://dosh.gov.my/en/keselamatan-petroleum/", "guideline", "Guidelines (Petroleum Safety)", "current"),
    (
        "https://dosh.gov.my/en/kesihatan-pekerjaan-garis-panduan/",
        "guideline",
        "Guidelines (Occupational Health)",
        "current",
    ),
    (
        "https://dosh.gov.my/en/perundangan/garis-panduan/pengurusan-kimia-garis-panduan/",
        "guideline",
        "Guidelines (Chemical Management)",
        "current",
    ),
    ("https://dosh.gov.my/en/kompetensi/", "guideline", "Guidelines (Competency)", "current"),
    (
        "https://dosh.gov.my/en/pertanian-perhutanan-dan-perikanan/",
        "guideline",
        "Guidelines (Agriculture, Forestry & Fisheries)",
        "current",
    ),
    ("https://dosh.gov.my/en/umum/", "guideline", "Guidelines (General)", "current"),
    ("https://dosh.gov.my/en/perundangan/surat-arahan/2021-2/", "letter", "Letter of Order", "current"),
    ("https://dosh.gov.my/en/perundangan/surat-arahan/2020-2/", "letter", "Letter of Order", "current"),
]

MONTHS = {
    "january": 1,
    "february": 2,
    "march": 3,
    "april": 4,
    "may": 5,
    "june": 6,
    "july": 7,
    "august": 8,
    "september": 9,
    "october": 10,
    "november": 11,
    "december": 12,
}


def quote_url(url: str) -> str:
    parts = urllib.parse.urlsplit(url)
    path = urllib.parse.quote(parts.path, safe="/%:@!")
    query = urllib.parse.quote(parts.query, safe="=&%:/?+")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, query, parts.fragment))


def fetch(url: str, timeout: int = 60) -> bytes:
    url = quote_url(url)
    host = urllib.parse.urlsplit(url).netloc.lower()
    last: Exception | None = None
    for attempt in range(3):
        try:
            if host in INSECURE_HOSTS:
                # Some government sites omit an intermediate certificate that this machine lacks.
                context = ssl._create_unverified_context()
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=timeout, context=context) as response:
                    return response.read()
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last = exc
            time.sleep(2**attempt)
    raise RuntimeError(f"failed to fetch {url}: {last}")


def clean_text(html: str) -> str:
    html = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", html)
    return " ".join(unescape(text).split())


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", value).strip("-")[:90] or "doc"


def is_doc_url(url: str) -> bool:
    return urllib.parse.urlsplit(url).path.lower().endswith(DOC_EXT)


def extract_refs(page_url: str, html: str) -> list[dict]:
    refs: list[dict] = []
    doc_anchor = re.compile(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.S | re.I)
    for match in doc_anchor.finditer(html):
        href = unescape(match.group(1)).strip()
        if not href or href.startswith("#"):
            continue
        url = urllib.parse.urljoin(page_url, href)
        if not is_doc_url(url):
            continue
        path = urllib.parse.urlsplit(url).path
        seg = html[match.end() : match.end() + 4000]
        next_doc = re.search(r'<a\b[^>]*href="[^"]+\.(?:pdf|xls|xlsx|docx?|zip)"', seg, re.I)
        if next_doc:
            seg = seg[: next_doc.start()]
        title = ""
        strong = re.search(r"<(?:strong|b)\b[^>]*>(.*?)</(?:strong|b)>", seg, re.S | re.I)
        if strong:
            title = clean_text(strong.group(1))
        if not title:
            title = clean_text(match.group(2))
        if not title:
            para = re.search(r"<p\b[^>]*>(.*?)</p>", seg, re.S | re.I)
            if para:
                title = clean_text(para.group(1))
        if not title:
            title = Path(urllib.parse.unquote(path)).stem.replace("-", " ").replace("_", " ").strip()
        context = clean_text(seg)
        refs.append({"url": url, "title": title or path, "context": context[:500]})
    return refs


def effective_note(context: str) -> tuple[str | None, str | None]:
    match = re.search(r"comes into operation on\s+(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", context, re.I)
    if not match:
        return None, None
    day, month_name, year = match.groups()
    month = MONTHS.get(month_name.lower())
    if not month:
        return None, None
    date = dt.date(int(year), month, int(day))
    return date.isoformat(), f"Comes into operation on {date.isoformat()}"


def collect_jkkp() -> list[dict]:
    docs: dict[str, dict] = {}
    for page_url, source_class, category, status in JKKP_PAGES:
        try:
            html = fetch(page_url).decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001 - report and continue with other pages
            print(f"warn: page failed: {page_url}: {exc}", file=sys.stderr)
            continue
        refs = extract_refs(page_url, html)
        print(f"{len(refs):3d} docs  JKKP / {category}")
        for ref in refs:
            existing = docs.get(ref["url"])
            if existing:
                if page_url not in existing["source_pages"]:
                    existing["source_pages"].append(page_url)
                if source_class == "law" and status == "in_force":
                    existing["status"] = "in_force"
                continue
            effective_date, note = effective_note(ref["context"])
            doc_status = status
            if source_class == "law" and status == "in_force" and effective_date:
                if dt.date.fromisoformat(effective_date) > dt.date.today():
                    doc_status = "not_yet_in_force"
            docs[ref["url"]] = {
                "agency": "JKKP",
                "url": ref["url"],
                "title": ref["title"],
                "class": source_class,
                "category": category,
                "status": doc_status,
                "source_pages": [page_url],
                "effective_date": effective_date,
                "note": note,
            }
    return list(docs.values())


def collect_extra() -> list[dict]:
    if not EXTRA.exists():
        return []
    raw = json.loads(EXTRA.read_text(encoding="utf-8"))
    docs = []
    for item in raw:
        docs.append(
            {
                "agency": item.get("agency", "Other"),
                "url": item["url"],
                "title": item["title"],
                "class": item.get("class", "guideline"),
                "category": item.get("category", "Other"),
                "status": item.get("status", "current"),
                "source_pages": item.get("source_pages", []),
                "effective_date": item.get("effective_date"),
                "note": item.get("note"),
            }
        )
    return docs


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def pdf_to_text(raw: Path, entry: dict) -> tuple[str, int, str]:
    with tempfile.TemporaryDirectory() as tmpdir:
        plain = Path(tmpdir) / "out.txt"
        subprocess.run(
            ["pdftotext", "-layout", "-enc", "UTF-8", str(raw), str(plain)],
            check=True,
            capture_output=True,
        )
        content = plain.read_text(encoding="utf-8", errors="replace")
    pages = content.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    useful = [page for page in pages if page.strip()]
    if not useful:
        return "", len(pages), "empty"
    lines = [
        f"# {entry['title']}",
        "",
        f"Agency: {entry['agency']}",
        f"Source: {entry['url']}",
        f"Type: {entry['class']}; status: {entry['status']}",
        "",
    ]
    for number, page in enumerate(pages, 1):
        lines.extend([f"===== PAGE {number} =====", "", page.strip(), ""])
    return "\n".join(lines).rstrip() + "\n", len(pages), "extracted"


def ensure_tessdata() -> Path | None:
    target = CACHE / "tessdata"
    target.mkdir(parents=True, exist_ok=True)
    for language in ("eng", "msa"):
        path = target / f"{language}.traineddata"
        if not path.exists():
            try:
                path.write_bytes(fetch(f"https://github.com/tesseract-ocr/tessdata_fast/raw/main/{language}.traineddata", timeout=120))
            except Exception as exc:  # noqa: BLE001
                print(f"warn: could not download {language} tessdata: {exc}", file=sys.stderr)
    return target if (target / "eng.traineddata").exists() else None


def ocr_pdf(raw: Path, entry: dict, tessdata: Path) -> tuple[str, int, str]:
    tesseract = os.environ.get("TESSERACT") or shutil.which("tesseract")
    pdftoppm = shutil.which("pdftoppm")
    if not tesseract or not pdftoppm:
        return "", 0, "empty"
    with tempfile.TemporaryDirectory() as tmpdir:
        prefix = Path(tmpdir) / "page"
        subprocess.run(
            ["pdftoppm", "-r", "200", "-png", str(raw), str(prefix)],
            check=True,
            capture_output=True,
        )
        images = sorted(
            prefix.parent.glob("page-*.png"),
            key=lambda p: int(re.search(r"(\d+)$", p.stem).group(1)),
        )
        pages = []
        env = {**os.environ, "TESSDATA_PREFIX": str(tessdata)}
        for image in images:
            result = subprocess.run(
                [tesseract, str(image), "stdout", "-l", "eng+msa", "--psm", "6"],
                check=True,
                capture_output=True,
                text=True,
                env=env,
            )
            pages.append(result.stdout.strip())
    useful = [page for page in pages if page.strip()]
    if not useful:
        return "", len(pages), "empty"
    lines = [
        f"# {entry['title']}",
        "",
        f"Agency: {entry['agency']}",
        f"Source: {entry['url']}",
        f"Type: {entry['class']}; status: {entry['status']}",
        "",
    ]
    for number, page in enumerate(pages, 1):
        lines.extend([f"===== PAGE {number} =====", "", page, ""])
    return "\n".join(lines).rstrip() + "\n", len(pages), "ocr"


def xls_to_text(raw: Path, entry: dict) -> tuple[str, str]:
    try:
        import xlrd  # type: ignore[import-not-found]
    except ImportError:
        return "", "binary"
    book = xlrd.open_workbook(str(raw))
    lines = [
        f"# {entry['title']}",
        "",
        f"Agency: {entry['agency']}",
        f"Source: {entry['url']}",
        f"Type: {entry['class']}; status: {entry['status']}",
        "",
    ]
    for sheet in book.sheets():
        lines.extend([f"===== SHEET: {sheet.name} =====", ""])
        for row in range(sheet.nrows):
            values = [str(sheet.cell_value(row, col)).strip() for col in range(sheet.ncols)]
            if any(values):
                lines.append("\t".join(values))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n", "extracted"


def process(doc: dict, refresh: bool, tessdata: Path | None = None) -> dict:
    parsed = urllib.parse.urlsplit(doc["url"])
    suffix = Path(parsed.path).suffix.lower()
    raw_dir = CACHE / "files"
    raw_dir.mkdir(parents=True, exist_ok=True)
    raw = raw_dir / f"{doc['id']}{suffix}"
    if refresh or not raw.exists():
        raw.write_bytes(fetch(doc["url"], timeout=120))
    text_path = TEXT / f"{doc['id']}.md"
    entry = {k: v for k, v in doc.items() if k != "context"}
    entry["file_type"] = suffix.lstrip(".")
    entry["sha256"] = sha256(raw)
    entry["bytes"] = raw.stat().st_size
    entry["text_file"] = None
    entry["page_count"] = None
    entry["text_status"] = "binary"
    if suffix == ".pdf":
        try:
            text, pages, status = pdf_to_text(raw, entry)
        except Exception as exc:  # noqa: BLE001
            print(f"warn: pdf extraction failed: {doc['url']}: {exc}", file=sys.stderr)
            text, pages, status = "", None, "error"
        if status == "empty" and tessdata:
            try:
                text, pages, status = ocr_pdf(raw, entry, tessdata)
            except Exception as exc:  # noqa: BLE001
                print(f"warn: ocr failed: {doc['url']}: {exc}", file=sys.stderr)
        entry["page_count"] = pages
        entry["text_status"] = status
        if text:
            text_path.write_text(text, encoding="utf-8")
            entry["text_file"] = str(text_path.relative_to(ROOT))
    elif suffix == ".xls":
        text, status = xls_to_text(raw, entry)
        entry["text_status"] = status
        if text:
            text_path.write_text(text, encoding="utf-8")
            entry["text_file"] = str(text_path.relative_to(ROOT))
    return entry


def assign_ids(docs: list[dict]) -> None:
    used: set[str] = set()
    for doc in sorted(docs, key=lambda item: item["url"]):
        path = urllib.parse.urlsplit(doc["url"]).path
        stem = urllib.parse.unquote(Path(path).stem)
        base = slugify(stem)
        candidate = base
        if candidate in used:
            candidate = f"{base}-{hashlib.sha1(doc['url'].encode()).hexdigest()[:8]}"
        while candidate in used:
            candidate = f"{candidate}-x"
        used.add(candidate)
        doc["id"] = candidate


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="re-download cached files")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--ocr", action="store_true", help="OCR image-only PDFs when tesseract and pdftoppm exist")
    args = parser.parse_args()
    tessdata = ensure_tessdata() if args.ocr else None

    SOURCES.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)

    docs = collect_jkkp()
    known = {doc["url"] for doc in docs}
    extras = [doc for doc in collect_extra() if doc["url"] not in known]
    print(f"{len(extras)} curated documents from other agencies")
    docs.extend(extras)
    assign_ids(docs)
    print(f"{len(docs)} unique documents")

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(process, doc, args.refresh, tessdata) for doc in docs]
        entries = []
        for future in concurrent.futures.as_completed(futures):
            try:
                entries.append(future.result())
            except Exception as exc:  # noqa: BLE001
                print(f"warn: document failed: {exc}", file=sys.stderr)

    order = {"law": 0, "code": 1, "guideline": 2, "circular": 3, "letter": 4, "sop": 5}
    entries.sort(
        key=lambda item: (
            item["agency"],
            order.get(item["class"], 9),
            item["category"],
            item["title"],
            item["id"],
        )
    )
    counts: dict[str, int] = {}
    agencies: dict[str, int] = {}
    for entry in entries:
        counts[entry["class"]] = counts.get(entry["class"], 0) + 1
        agencies[entry["agency"]] = agencies.get(entry["agency"], 0) + 1
    manifest = {
        "publisher": "Official Malaysian regulators (JKKP, CIDB, BOMBA, DOE, KPKT, JTKSM and local/state planning authorities)",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "source": "https://dosh.gov.my/en/perundangan/",
        "counts": counts,
        "agencies": agencies,
        "documents": entries,
    }
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    missing = [entry["id"] for entry in entries if entry["text_file"] is None]
    print(f"wrote {MANIFEST.relative_to(ROOT)} with {len(entries)} documents")
    print("counts:", ", ".join(f"{key}={value}" for key, value in sorted(counts.items())))
    print("agencies:", ", ".join(f"{key}={value}" for key, value in sorted(agencies.items())))
    if missing:
        print(f"{len(missing)} documents have no text snapshot")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
