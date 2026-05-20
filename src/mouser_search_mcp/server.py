"""MCP server exposing the Mouser Electronics Search API as tools."""

from __future__ import annotations

import os
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

BASE_URL = "https://api.mouser.com/api"
DEFAULT_TIMEOUT = 30.0

mcp = FastMCP("mouser-search")


def _api_key() -> str:
    key = os.environ.get("MOUSER_API_KEY", "").strip()
    if not key:
        raise RuntimeError(
            "MOUSER_API_KEY environment variable is not set. "
            "Get a Search API key at https://www.mouser.com/api-search/"
        )
    return key


async def _request(method: str, path: str, *, json_body: dict[str, Any] | None = None) -> Any:
    params = {"apiKey": _api_key()}
    async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as client:
        resp = await client.request(
            method,
            f"{BASE_URL}{path}",
            params=params,
            json=json_body,
            headers={"Accept": "application/json"},
        )
        resp.raise_for_status()
        if not resp.content:
            return {}
        return resp.json()


def _clean(d: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in d.items() if v is not None}


@mcp.tool()
async def search_by_keyword(
    keyword: str,
    records: int = 25,
    starting_record: int = 0,
    search_options: str | None = None,
    search_with_signup_language: bool = False,
    mouser_pays_customs_and_duties: bool = False,
) -> Any:
    """Search Mouser parts by keyword. Returns up to 50 parts per call.

    Args:
        keyword: Free-text search term (part number fragment, description, etc.).
        records: Number of records to return (max 50).
        starting_record: Offset into the result set for paging.
        search_options: Filter. One of "None", "Rohs", "InStock", "RohsAndInStock".
        search_with_signup_language: Search using the language tied to your API key.
        mouser_pays_customs_and_duties: If true, prices include Mouser-paid duties.
    """
    body = {
        "SearchByKeywordRequest": _clean(
            {
                "keyword": keyword,
                "records": records,
                "startingRecord": starting_record,
                "searchOptions": search_options,
                "searchWithYourSignUpLanguage": "true" if search_with_signup_language else None,
                "mouserPaysCustomsAndDuties": mouser_pays_customs_and_duties,
            }
        )
    }
    return await _request("POST", "/v1/search/keyword", json_body=body)


@mcp.tool()
async def search_by_part_number(
    mouser_part_number: str,
    part_search_options: str | None = None,
    mouser_pays_customs_and_duties: bool = False,
) -> Any:
    """Search Mouser parts by part number. Up to 10 part numbers, pipe-separated.

    Args:
        mouser_part_number: One or more part numbers separated by `|`. Each
            part number must be 3-40 characters. Example:
            "494-JANTX2N2222A|610-2N2222-TL|637-2N2222A".
        part_search_options: One of "None" or "Exact" (exact-match only).
        mouser_pays_customs_and_duties: If true, prices include Mouser-paid duties.
    """
    body = {
        "SearchByPartRequest": _clean(
            {
                "mouserPartNumber": mouser_part_number,
                "partSearchOptions": part_search_options,
                "mouserPaysCustomsAndDuties": mouser_pays_customs_and_duties,
            }
        )
    }
    return await _request("POST", "/v1/search/partnumber", json_body=body)


@mcp.tool()
async def search_by_keyword_and_manufacturer(
    keyword: str,
    manufacturer_name: str,
    records: int = 25,
    page_number: int = 1,
    search_options: str | None = None,
    search_with_signup_language: bool = False,
    mouser_pays_customs_and_duties: bool = False,
) -> Any:
    """Search Mouser parts by keyword filtered to a specific manufacturer (V2).

    Args:
        keyword: Free-text search term.
        manufacturer_name: Exact manufacturer name. Use `list_manufacturers` to
            discover valid names.
        records: Number of records to return (max 50).
        page_number: 1-based page number (paging unit is `records`).
        search_options: One of "None", "Rohs", "InStock", "RohsAndInStock".
        search_with_signup_language: Search using the language tied to your API key.
        mouser_pays_customs_and_duties: If true, prices include Mouser-paid duties.
    """
    body = {
        "SearchByKeywordMfrNameRequest": _clean(
            {
                "keyword": keyword,
                "manufacturerName": manufacturer_name,
                "records": records,
                "pageNumber": page_number,
                "searchOptions": search_options,
                "searchWithYourSignUpLanguage": "true" if search_with_signup_language else None,
                "mouserPaysCustomsAndDuties": mouser_pays_customs_and_duties,
            }
        )
    }
    return await _request("POST", "/v2/search/keywordandmanufacturer", json_body=body)


@mcp.tool()
async def search_by_part_number_and_manufacturer(
    mouser_part_number: str,
    manufacturer_name: str,
    part_search_options: str | None = None,
    mouser_pays_customs_and_duties: bool = False,
) -> Any:
    """Search Mouser parts by part number filtered to a manufacturer (V2).

    Args:
        mouser_part_number: One or more part numbers separated by `|`. Each
            part number must be 3-40 characters.
        manufacturer_name: Exact manufacturer name. Use `list_manufacturers` to
            discover valid names.
        part_search_options: One of "None" or "Exact" (exact-match only).
        mouser_pays_customs_and_duties: If true, prices include Mouser-paid duties.
    """
    body = {
        "SearchByPartMfrNameRequest": _clean(
            {
                "mouserPartNumber": mouser_part_number,
                "manufacturerName": manufacturer_name,
                "partSearchOptions": part_search_options,
                "mouserPaysCustomsAndDuties": mouser_pays_customs_and_duties,
            }
        )
    }
    return await _request("POST", "/v2/search/partnumberandmanufacturer", json_body=body)


@mcp.tool()
async def list_manufacturers() -> Any:
    """Return the full list of manufacturer names known to the Mouser Search API (V2)."""
    return await _request("GET", "/v2/search/manufacturerlist")


def main() -> None:
    """Console entry point. Runs the MCP server over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
