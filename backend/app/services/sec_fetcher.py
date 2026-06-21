"""SEC EDGAR fetcher service."""
import logging
from datetime import datetime

import httpx

from app.utils.api_metrics import track

logger = logging.getLogger(__name__)

HEADERS = {"User-Agent": "PaperTrade/1.0 (papertrade@example.com)"}


def fetch_insider_filings(cik: str, ticker: str, limit: int = 5) -> list[dict]:
    """Fetch recent SEC filings for a ticker.

    Returns list of {form_type, filer_name, filing_date, link, description}
    """
    results = _fetch_form4(ticker, limit)
    if results:
        logger.info("SEC EDGAR fetched %d filings for %s", len(results), ticker)
        return results

    logger.warning("No SEC filings for %s", ticker)
    return []


def _fetch_form4(ticker: str, limit: int) -> list[dict]:
    try:
        url = (
            f"https://www.sec.gov/cgi-bin/browse-edgar"
            f"?action=getcompany&CIK={ticker}&type=4&output=atom&count={limit}"
        )
        response = httpx.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()

        import xml.etree.ElementTree as ET
        root = ET.fromstring(response.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        filings = []

        for entry in root.findall("atom:entry", ns):
            title = entry.find("atom:title", ns)
            filing_date = entry.find("atom:updated", ns)
            link = entry.find("atom:link", ns)

            filings.append({
                "form_type": title.text.strip() if title is not None else "Form 4",
                "filer_name": ticker,
                "filing_date": filing_date.text if filing_date is not None else "",
                "link": link.attrib.get("href", "") if link is not None else "",
                "description": "",
            })

        track("sec_edgar", True)
        return filings[:limit]
    except Exception:
        track("sec_edgar", False, error="exception")
        logger.exception("SEC EDGAR fetch failed for %s", ticker)
        return []
