#!/usr/bin/env python3
"""
Test Google Sheets Multi-Sheet Reading
"""

import asyncio
import logging
from app.seo.sheets_reader import get_sheets_reader

# Set up logging to see details
logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s:%(message)s')
logger = logging.getLogger(__name__)

async def test_sheets():
    """Test reading all sheets from Google Sheets"""
    
    print("=" * 80)
    print("Testing Google Sheets Multi-Sheet Reading")
    print("=" * 80)
    
    try:
        # Get sheets reader
        reader = get_sheets_reader()
        
        # Read all sheets
        print("\nReading all sheets from spreadsheet...")
        df = await reader.read_sheet()
        
        print("\n" + "=" * 80)
        print("RESULTS:")
        print("=" * 80)
        print(f"Total rows loaded: {len(df)}")
        print(f"Total columns: {len(df.columns)}")
        print(f"\nColumns: {df.columns.tolist()}")
        
        # Check if _source_sheet column exists (added when reading multiple sheets)
        if '_source_sheet' in df.columns:
            print("\n✅ Multiple sheets were combined!")
            print(f"\nSheets found:")
            for sheet_name in df['_source_sheet'].unique():
                count = len(df[df['_source_sheet'] == sheet_name])
                print(f"  - {sheet_name}: {count} rows")
        else:
            print("\n⚠️  Only one sheet was read (or _source_sheet column missing)")
        
        # Show sample of data
        if not df.empty:
            print("\nFirst 3 rows:")
            print(df.head(3).to_string())
        
        print("\n" + "=" * 80)
        print("✅ Test Complete")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_sheets())
