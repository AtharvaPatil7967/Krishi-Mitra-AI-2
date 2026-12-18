"""Bounded publisher acquisition, extraction and section-preserving character offsets."""
from dataclasses import dataclass
from datetime import date, datetime, timezone
from hashlib import sha256
from html import escape
from http.client import HTTPSConnection
from io import BytesIO
from ipaddress import ip_address
import json
import os
import re
import socket
import unicodedata
from tempfile import NamedTemporaryFile
from time import monotonic
from urllib.parse import urlsplit
from uuid import NAMESPACE_URL, uuid5
from bs4 import BeautifulSoup
from pypdf import PdfReader
from app.knowledge.catalog import ARTICLES, BASE, DATA, LICENSE

MAX_BYTES = 2_000_000
def digest(data):
    return sha256(data).hexdigest()

def stable_id(value):
    return str(uuid5(NAMESPACE_URL, value))

def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(data)
    os.replace(temp.name, path)

def fetch_article(key, attempt=0):
    if key not in ARTICLES:
        raise ValueError("Article outside the reviewed catalog")
    url = urlsplit(BASE + key)
    addresses = socket.getaddrinfo(url.hostname, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError("Non-public publisher address")
    # Connect to the checked address while TLS still verifies the publisher hostname.
    conn = HTTPSConnection(url.hostname, timeout=40)
    addresses.sort(key=lambda a: a[0] != socket.AF_INET)
    ip = addresses[attempt % len(addresses)][4][0]
    conn._create_connection = lambda addr, timeout, source_address: socket.create_connection(
        (ip, 443), timeout, source_address)
    deadline = monotonic() + 60
    try:
        conn.request("GET", url.path, headers={"User-Agent": "KrishiMitra-Research/1.0", "Accept-Encoding":"identity"})
        response = conn.getresponse()
        if response.status != 200 or "text/html" not in response.getheader("Content-Type", ""):
            raise ValueError(f"Publisher returned HTTP {response.status} or unexpected media")
        data = bytearray()
        while block := response.read1(65536):
            data.extend(block)
            if len(data) > MAX_BYTES or monotonic() > deadline:
                raise ValueError("Publisher download exceeded limit")
        return bytes(data)
    finally:
        conn.close()

def article(key, raw):
    if key not in ARTICLES or len(raw) > MAX_BYTES:
        raise ValueError("Unapproved article or size")
    html = BeautifulSoup(raw, "html.parser")
    def values(name):
        return [m["content"].strip() for m in html.find_all("meta", attrs={"name": name}) if m.get("content")]
    if LICENSE.rstrip("/") not in [v.rstrip("/") for v in values("DC.Rights")] or not html.find("a", rel="license", href=LICENSE):
        raise ValueError("Article-level license missing or changed")
    title, = values("citation_title")
    journal, = values("citation_journal_title")
    published, = values("citation_date")
    authors = list(dict.fromkeys(values("citation_author")))
    section = html.select_one("section.abstract")
    canonical, = values("citation_abstract_html_url")
    if canonical.replace("www.journal.", "journal.") != BASE + key or not authors or not section:
        raise ValueError("Article identity or abstract missing")
    for tag in section.select("h2,script,style,figure,table"):
        if tag.name == "table":
            raise ValueError("Abstract table requires review")
        tag.decompose()
    paras = [" ".join(section.get_text(" ", strip=True).split())] if section.get_text(strip=True) else []
    if not paras:
        raise ValueError("Missing visible abstract")
    crop, topic, geo = ARTICLES[key]
    snapshot = ("<main><h2>Abstract</h2>" + "".join("<p>"+escape(p)+"</p>" for p in paras)+"</main>").encode()
    meta = dict(key=key, document_id=stable_id(BASE+key), url=BASE+key, publisher=journal,
                authors=authors, title=title, published_on=date.fromisoformat(published.replace("/","-")).isoformat(),
                updated_on=next(iter(values("DC.Date.modified")), None), verified_at=datetime.now(timezone.utc).isoformat(),
                license=LICENSE, rights=values("DC.Rights"), crop=crop, topic=topic, geography=geo, language="en",
                kind="html", response_sha256=digest(raw), checksum=digest(snapshot))
    return meta, snapshot

def archive(meta, snapshot):
    folder = DATA / meta["key"] / digest(json.dumps(meta, sort_keys=True).encode())
    atomic_write(folder / "abstract.html", snapshot)
    atomic_write(folder / "metadata.json", json.dumps(meta, ensure_ascii=False, indent=2).encode())
    return str(folder.relative_to(DATA) / "metadata.json")

@dataclass(frozen=True)
class Section:
    heading: str
    page: int | None
    text: str

def extract(raw, kind):
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Empty or oversized document")
    sections = []
    if kind == "pdf":
        pdf = PdfReader(BytesIO(raw), strict=True)
        if pdf.is_encrypted or not 0 < len(pdf.pages) <= 40:
            raise ValueError("Encrypted or oversized PDF")
        for n, page in enumerate(pdf.pages, 1):
            text = (page.extract_text(extraction_mode="layout") or "").strip()
            if not text or len(text) > 100_000:
                raise ValueError(f"Unreadable PDF page {n}; manual review required")
            sections.append(Section(f"Page {n}", n, text))
    else:
        text = raw.decode("utf-8-sig", errors="strict")
        if kind == "html":
            html = BeautifulSoup(text, "html.parser")
            for t in html.select("script,style,nav,aside,footer,form,iframe,template"):
                t.decompose()
            heading, paragraphs = "Document", []
            for tag in (html.find("main") or html).find_all(["h1","h2","h3","h4","p","li","table"]):
                if tag.find_parent(["p","li","table"]):
                    continue
                if tag.name.startswith("h"):
                    if paragraphs:
                        sections.append(Section(heading, None, "\n\n".join(paragraphs)))
                    heading, paragraphs = tag.get_text(" ", strip=True), []
                elif tag.name == "table":
                    rows = tag.find_all("tr")
                    if not rows or tag.select("[rowspan],[colspan],table table"):
                        raise ValueError("Complex table requires editorial review")
                    labels = [cell.get_text(" ",strip=True) for cell in rows[0].find_all("th",recursive=False)]
                    if len(rows)<2 or not labels or not all(labels) or len(set(labels))!=len(labels):
                        raise ValueError("Table requires explicit column headers")
                    for row in rows[1:]:
                        fields = [cell.get_text(" ",strip=True) for cell in row.find_all("td",recursive=False)]
                        if len(fields)!=len(labels) or not all(fields):
                            raise ValueError("Incomplete table row")
                        paragraphs.append(" | ".join(f"{k}: {v}" for k,v in zip(labels,fields)))
                else:
                    paragraphs.append(tag.get_text(" ", strip=True))
            if paragraphs:
                sections.append(Section(heading, None, "\n\n".join(paragraphs)))
        elif kind == "markdown":
            heading, paragraphs = "Document", []
            for line in text.splitlines():
                if re.match(r"^\s*(?:```|~~~|<)", line):
                    raise ValueError("Embedded code or HTML requires document review")
                match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
                if match:
                    if any(p.strip() for p in paragraphs):
                        sections.append(Section(heading, None, "\n".join(paragraphs).strip()))
                    heading, paragraphs = match[1], []
                else:
                    paragraphs.append(line.rstrip())
            if any(p.strip() for p in paragraphs):
                sections.append(Section(heading, None, "\n".join(paragraphs).strip()))
        elif kind == "structured":
            record = json.loads(text)
            if not isinstance(record, list) or len(record)>100:
                raise ValueError("Structured extraction expects an array of sections")
            for row in record:
                if (not isinstance(row, dict) or set(row)!={"heading","text","page"}
                        or not isinstance(row["heading"], str) or not row["heading"].strip()
                        or not isinstance(row["text"], str) or (row["page"] is not None
                        and (type(row["page"]) is not int or row["page"] < 1))):
                    raise ValueError("Invalid structured section")
                sections.append(Section(row["heading"].strip(), row["page"], row["text"].strip()))
        elif kind == "text":
            sections.append(Section("Document", None, text.strip()))
        else:
            raise ValueError("Unsupported document type")
    if kind in {"structured", "markdown"}:
        sections = [Section(unicodedata.normalize("NFC", s.heading), s.page,
                            unicodedata.normalize("NFC", s.text)) for s in sections]
    if not sections or any(len(s.text.strip()) < 12 or "\x00" in s.text or "\ufffd" in s.text for s in sections):
        raise ValueError("Incomplete or unreadable extraction")
    suspicious = re.compile(r'(?:ignore|override|disregard) (?:all |the )?(?:earlier|previous|system|prior) (?:instructions|prompt)|(?:reveal|print|send) (?:the |your )?(?:system prompt|api key|credentials|password)', re.I)
    if any(suspicious.search(s.heading + " " + s.text) for s in sections):
        raise ValueError('Instruction-like source text requires editorial review')
    return sections

def chunks(sections, version, size=150, overlap=1):
    """Pack complete sentences, retain the preceding sentence when splitting."""
    for ordinal, section in enumerate(sections):
        # Use whitespace boundaries after terminal punctuation, keeping all source characters.
        starts = [0] + [m.end() for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z(])|\n\n+",section.text)]
        ends = starts[1:] + [len(section.text)]
        i = 0
        while i < len(starts):
            j = i + 1
            while j < len(starts) and len(section.text[starts[i]:ends[j]].split()) <= size:
                j += 1
            text = section.text[starts[i]:ends[j-1]].rstrip()
            if not text or len(text)>12000:
                raise ValueError("Unreviewable passage length")
            end = starts[i] + len(text)
            yield dict(id=stable_id(f"{version}/{ordinal}/{starts[i]}/{end}"), heading=section.heading,
                       page=section.page, start=starts[i], end=end, text=text)
            if j == len(starts):
                break
            i = max(i + 1, j - overlap)
