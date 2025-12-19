"""
Google Sheets Reader for SEO Data
Handles live Sheets API access and DataFrame conversion
Supports both authenticated (service account) and public sheet access
"""

import os
import logging
from typing import Dict, Any, List, Optional
import pandas as pd
import requests
import io
import re

import gspread
from google.oauth2 import service_account

logger = logging.getLogger(__name__)


class SheetsReader:
    """
    Reader for Google Sheets SEO data
    
    Handles:
    - Live Sheets API access
    - DataFrame conversion
    - Schema-safe access
    """
    
    def __init__(self, credentials_path: Optional[str] = None, sheet_url: Optional[str] = None):
        """
        Initialize Sheets reader
        
        Args:
            credentials_path: Path to credentials.json (optional)
            sheet_url: Google Sheet URL (optional, can be set later)
        """
        self.client = None
        self.credentials_path = credentials_path
        self.sheet_url = sheet_url or os.getenv("SEO_SHEET_URL")
        
        # CRITICAL: Warn if SEO Sheet URL is missing
        if not self.sheet_url:
            logger.warning("SEO_SHEET_URL not found in environment! Set it in .env file.")
            logger.warning("SEO queries will fail until sheet URL is configured.")
        
        self._initialize_client()
    
    def _initialize_client(self) -> None:
        """Initialize Google Sheets client with credentials (optional for public sheets)"""
        creds_path = self._find_credentials_path()
        
        # If credentials exist, use authenticated access
        if creds_path and os.path.exists(creds_path):
            try:
                logger.info(f"🔑 Loading Sheets credentials from: {creds_path}")
                credentials = service_account.Credentials.from_service_account_file(
                    creds_path,
                    scopes=[
                        "https://www.googleapis.com/auth/spreadsheets.readonly",
                        "https://www.googleapis.com/auth/drive.readonly"
                    ]
                )
                
                self.client = gspread.authorize(credentials)
                logger.info("✅ Sheets client initialized successfully (authenticated)")
                logger.info("   Can read multiple worksheets from spreadsheet")
                logger.info("")
                logger.info("   IMPORTANT: Ensure service account has access to your spreadsheet!")
                logger.info("   1. Open credentials.json and find the 'client_email' value")
                logger.info("   2. Share your Google Sheet with that email address (Viewer permission)")
                logger.info("   3. Without this, you'll only be able to read the first sheet via public CSV export")
                return
            
            except Exception as e:
                logger.error(f"❌ Failed to initialize authenticated Sheets client: {e}")
                logger.error("   Will fall back to public CSV export (first sheet only)")
        else:
            logger.warning(f"⚠️  No credentials found at: {creds_path}")
            logger.warning("   Searched locations:")
            logger.warning(f"     1. Env var GOOGLE_APPLICATION_CREDENTIALS")
            logger.warning(f"     2. Project root: credentials.json")
            logger.warning(f"     3. Current directory: credentials.json")
        
        # No credentials - will use public access for CSV export
        logger.warning("⚠️  No authenticated client available")
        logger.warning("   Will use public CSV export (first sheet only)")
        self.client = None
    
    def _find_credentials_path(self) -> Optional[str]:
        """Find credentials.json path (same logic as GA4)"""
        if self.credentials_path:
            return self.credentials_path
        
        env_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if env_path:
            return env_path
        
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        root_creds = os.path.join(project_root, "credentials.json")
        if os.path.exists(root_creds):
            return root_creds
        
        current_creds = os.path.join(os.getcwd(), "credentials.json")
        if os.path.exists(current_creds):
            return current_creds
        
        return None
    
    def _normalize_column_name(self, col: str) -> str:
        """
        Normalize column name for safe access
        
        Args:
            col: Original column name
            
        Returns:
            Normalized column name (lowercase, underscores)
        """
        return col.strip().lower().replace(" ", "_").replace("-", "_")
    
    async def read_sheet(self, sheet_url: Optional[str] = None, worksheet_name: str = None) -> pd.DataFrame:
        """
        Read Google Sheet and convert to DataFrame
        If worksheet_name is provided, reads that specific sheet.
        If gid is in URL, reads that specific sheet.
        Otherwise, reads ALL worksheets and combines them.
        
        Args:
            sheet_url: Google Sheet URL (uses default if not provided)
            worksheet_name: Worksheet name (optional - if None, reads all sheets)
            
        Returns:
            pandas DataFrame with normalized column names
        """
        import asyncio
        
        url = sheet_url or self.sheet_url
        if not url:
            raise ValueError("Sheet URL not provided. Set SEO_SHEET_URL env var or pass sheet_url")
        
        logger.info(f"Reading Google Sheet: {url}")
        
        # Extract sheet ID from URL
        match = re.search(r'/spreadsheets/d/([a-zA-Z0-9-_]+)', url)
        if not match:
            raise ValueError(f"Could not extract sheet ID from URL: {url}")
        
        sheet_id = match.group(1)
        
        # Check if gid is specified in URL
        gid_match = re.search(r'[#&]gid=([0-9]+)', url)
        
        # If gid in URL or worksheet_name specified, read single sheet
        if gid_match or worksheet_name:
            return await self._read_single_sheet(sheet_id, gid_match, worksheet_name, url)
        
        # Otherwise, read ALL sheets and combine
        return await self._read_all_sheets(sheet_id, url)
    
    async def _read_single_sheet(self, sheet_id: str, gid_match, worksheet_name: str, url: str) -> pd.DataFrame:
        """Read a single worksheet"""
        import asyncio
        
        try:
            logger.info("Attempting public CSV export for single sheet")
            
            if gid_match:
                gid = gid_match.group(1)
                csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"
                logger.info(f"Using worksheet gid={gid} from URL")
            else:
                # Default to first sheet
                csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
                logger.info("Using first worksheet")
            
            def _download_csv():
                response = requests.get(csv_url, timeout=30)
                response.raise_for_status()
                return response.text
            
            csv_data = await asyncio.to_thread(_download_csv)
            df = pd.read_csv(io.StringIO(csv_data))
            logger.info(f"Successfully loaded single sheet: {len(df)} rows")
            
        except Exception as csv_error:
            # Fallback to authenticated access
            if self.client is None:
                raise ValueError(f"Public CSV access failed and no credentials available: {csv_error}")
            
            logger.info(f"Public CSV failed, trying authenticated gspread client")
            
            def _read_sheet():
                sheet = self.client.open_by_url(url)
                worksheet = sheet.worksheet(worksheet_name or "Sheet1")
                data = worksheet.get_all_records()
                return data
            
            data = await asyncio.to_thread(_read_sheet)
            df = pd.DataFrame(data)
            logger.info(f"Successfully loaded via authenticated access: {len(df)} rows")
        
        if df.empty:
            logger.warning("Sheet is empty")
            return pd.DataFrame()
        
        # Normalize column names
        df.columns = [self._normalize_column_name(col) for col in df.columns]
        
        return df
    
    async def _read_all_sheets(self, sheet_id: str, url: str) -> pd.DataFrame:
        """Read ALL worksheets and combine them into one DataFrame"""
        import asyncio
        
        logger.info("=" * 60)
        logger.info("Reading ALL worksheets from Google Sheet...")
        logger.info("=" * 60)
        
        # Use authenticated access for multi-sheet reading
        if self.client is None:
            logger.error("❌ No authenticated client available!")
            logger.error("   Sheets API requires credentials to read multiple sheets.")
            logger.error("   Reading first sheet only as fallback.")
            logger.error("   To fix: Ensure credentials.json exists and has Sheets API access")
            return await self._read_single_sheet(sheet_id, None, None, url)
        
        try:
            def _read_all():
                logger.info(f"Opening spreadsheet: {url}")
                spreadsheet = self.client.open_by_url(url)
                worksheets = spreadsheet.worksheets()
                
                logger.info(f"Found {len(worksheets)} worksheets:")
                for ws in worksheets:
                    logger.info(f"  - {ws.title}")
                
                all_dfs = []
                for i, ws in enumerate(worksheets, 1):
                    try:
                        logger.info(f"[{i}/{len(worksheets)}] Reading worksheet '{ws.title}'...")
                        data = ws.get_all_records()
                        
                        if data:  # Only include non-empty sheets
                            df = pd.DataFrame(data)
                            df['_source_sheet'] = ws.title  # Track which sheet data came from
                            all_dfs.append(df)
                            logger.info(f"  ✅ Loaded '{ws.title}': {len(df)} rows, {len(df.columns)} columns")
                        else:
                            logger.info(f"  ⚠️  Skipped '{ws.title}': Empty sheet")
                    
                    except Exception as e:
                        logger.warning(f"  ❌ Failed to read '{ws.title}': {e}")
                
                return all_dfs
            
            all_dfs = await asyncio.to_thread(_read_all)
            
            if not all_dfs:
                logger.warning("No data found in any worksheet")
                return pd.DataFrame()
            
            # Combine all DataFrames
            logger.info(f"\nCombining {len(all_dfs)} worksheets...")
            combined_df = pd.concat(all_dfs, ignore_index=True, sort=False)
            
            # Normalize column names
            combined_df.columns = [self._normalize_column_name(col) for col in combined_df.columns]
            
            logger.info("=" * 60)
            logger.info(f"✅ SUCCESS: Combined {len(all_dfs)} worksheets")
            logger.info(f"   Total rows: {len(combined_df)}")
            logger.info(f"   Total columns: {len(combined_df.columns)}")
            logger.info(f"   Columns: {combined_df.columns.tolist()[:10]}..." if len(combined_df.columns) > 10 else f"   Columns: {combined_df.columns.tolist()}")
            logger.info("=" * 60)
            
            return combined_df
            
        except Exception as e:
            logger.error(f"❌ Failed to read all sheets: {e}", exc_info=True)
            logger.warning("Falling back to first sheet only")
            return await self._read_single_sheet(sheet_id, None, None, url)


# Singleton instance
_sheets_reader: Optional[SheetsReader] = None


def get_sheets_reader() -> SheetsReader:
    """Get or create Sheets reader singleton"""
    global _sheets_reader
    if _sheets_reader is None:
        _sheets_reader = SheetsReader()
    return _sheets_reader
