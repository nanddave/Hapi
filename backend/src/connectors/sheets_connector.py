"""
Google Sheets connector implementation.
"""

from typing import Dict, Any, Optional, Tuple, List
from loguru import logger
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from .base import BaseConnector, BaseAction, ConnectorType, ActionParameter
from .registry import register_connector


# ==================== ACTIONS ====================

class ReadSheetAction(BaseAction):
    """Read data from a Google Sheet."""

    @property
    def name(self) -> str:
        return "read_sheet"

    @property
    def description(self) -> str:
        return "Read data from a Google Sheet"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("spreadsheet_id", "string", required=True, description="Spreadsheet ID", example="1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"),
            ActionParameter("range", "string", required=True, description="A1 notation range", example="Sheet1!A1:D10"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute read sheet action."""
        try:
            service = self.connector.get_service()

            result = service.spreadsheets().values().get(
                spreadsheetId=params['spreadsheet_id'],
                range=params['range']
            ).execute()

            values = result.get('values', [])

            logger.info(f"Read {len(values)} rows from sheet")
            return {
                "success": True,
                "range": result.get('range'),
                "rows": len(values),
                "columns": len(values[0]) if values else 0,
                "values": values,
            }

        except HttpError as e:
            logger.error(f"Sheets API error: {e}")
            raise Exception(f"Failed to read sheet: {str(e)}")


class WriteRowAction(BaseAction):
    """Write a row to a Google Sheet."""

    @property
    def name(self) -> str:
        return "write_row"

    @property
    def description(self) -> str:
        return "Append a row to a Google Sheet"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("spreadsheet_id", "string", required=True, description="Spreadsheet ID", example="1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"),
            ActionParameter("range", "string", required=True, description="Sheet name or range", example="Sheet1"),
            ActionParameter("values", "array", required=True, description="Row values as array", example=["John", "Doe", 30, "john@example.com"]),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute write row action."""
        try:
            service = self.connector.get_service()

            body = {
                'values': [params['values']]
            }

            result = service.spreadsheets().values().append(
                spreadsheetId=params['spreadsheet_id'],
                range=params['range'],
                valueInputOption='USER_ENTERED',
                body=body
            ).execute()

            logger.info(f"Appended row to sheet")
            return {
                "success": True,
                "spreadsheet_id": params['spreadsheet_id'],
                "updated_range": result.get('updates', {}).get('updatedRange'),
                "updated_rows": result.get('updates', {}).get('updatedRows'),
                "updated_columns": result.get('updates', {}).get('updatedColumns'),
                "updated_cells": result.get('updates', {}).get('updatedCells'),
            }

        except HttpError as e:
            logger.error(f"Sheets API error: {e}")
            raise Exception(f"Failed to write row: {str(e)}")


class UpdateCellAction(BaseAction):
    """Update a specific cell in a Google Sheet."""

    @property
    def name(self) -> str:
        return "update_cell"

    @property
    def description(self) -> str:
        return "Update a specific cell value"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("spreadsheet_id", "string", required=True, description="Spreadsheet ID", example="1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"),
            ActionParameter("range", "string", required=True, description="Cell reference (A1 notation)", example="Sheet1!B2"),
            ActionParameter("value", "string", required=True, description="New cell value", example="Updated Value"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute update cell action."""
        try:
            service = self.connector.get_service()

            body = {
                'values': [[params['value']]]
            }

            result = service.spreadsheets().values().update(
                spreadsheetId=params['spreadsheet_id'],
                range=params['range'],
                valueInputOption='USER_ENTERED',
                body=body
            ).execute()

            logger.info(f"Updated cell {params['range']}")
            return {
                "success": True,
                "spreadsheet_id": params['spreadsheet_id'],
                "updated_range": result.get('updatedRange'),
                "updated_rows": result.get('updatedRows'),
                "updated_columns": result.get('updatedColumns'),
                "updated_cells": result.get('updatedCells'),
            }

        except HttpError as e:
            logger.error(f"Sheets API error: {e}")
            raise Exception(f"Failed to update cell: {str(e)}")


class CreateSheetAction(BaseAction):
    """Create a new sheet in a spreadsheet."""

    @property
    def name(self) -> str:
        return "create_sheet"

    @property
    def description(self) -> str:
        return "Create a new sheet/tab in a spreadsheet"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("spreadsheet_id", "string", required=True, description="Spreadsheet ID", example="1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"),
            ActionParameter("title", "string", required=True, description="Sheet title", example="New Sheet"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute create sheet action."""
        try:
            service = self.connector.get_service()

            request_body = {
                'requests': [{
                    'addSheet': {
                        'properties': {
                            'title': params['title']
                        }
                    }
                }]
            }

            result = service.spreadsheets().batchUpdate(
                spreadsheetId=params['spreadsheet_id'],
                body=request_body
            ).execute()

            sheet_properties = result['replies'][0]['addSheet']['properties']

            logger.info(f"Created new sheet: {params['title']}")
            return {
                "success": True,
                "spreadsheet_id": params['spreadsheet_id'],
                "sheet_id": sheet_properties['sheetId'],
                "title": sheet_properties['title'],
            }

        except HttpError as e:
            logger.error(f"Sheets API error: {e}")
            raise Exception(f"Failed to create sheet: {str(e)}")


class DeleteRowAction(BaseAction):
    """Delete a row from a Google Sheet."""

    @property
    def name(self) -> str:
        return "delete_row"

    @property
    def description(self) -> str:
        return "Delete a row from a sheet"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("spreadsheet_id", "string", required=True, description="Spreadsheet ID", example="1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"),
            ActionParameter("sheet_id", "number", required=True, description="Sheet ID (not name)", example=0),
            ActionParameter("row_index", "number", required=True, description="Row index to delete (0-based)", example=5),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute delete row action."""
        try:
            service = self.connector.get_service()

            row_index = int(params['row_index'])
            request_body = {
                'requests': [{
                    'deleteDimension': {
                        'range': {
                            'sheetId': int(params['sheet_id']),
                            'dimension': 'ROWS',
                            'startIndex': row_index,
                            'endIndex': row_index + 1
                        }
                    }
                }]
            }

            service.spreadsheets().batchUpdate(
                spreadsheetId=params['spreadsheet_id'],
                body=request_body
            ).execute()

            logger.info(f"Deleted row {row_index}")
            return {
                "success": True,
                "spreadsheet_id": params['spreadsheet_id'],
                "sheet_id": params['sheet_id'],
                "deleted_row": row_index,
            }

        except HttpError as e:
            logger.error(f"Sheets API error: {e}")
            raise Exception(f"Failed to delete row: {str(e)}")


class GetSheetMetadataAction(BaseAction):
    """Get metadata about a spreadsheet."""

    @property
    def name(self) -> str:
        return "get_sheet_metadata"

    @property
    def description(self) -> str:
        return "Get metadata and properties of a spreadsheet"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("spreadsheet_id", "string", required=True, description="Spreadsheet ID", example="1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute get sheet metadata action."""
        try:
            service = self.connector.get_service()

            result = service.spreadsheets().get(
                spreadsheetId=params['spreadsheet_id']
            ).execute()

            sheets = []
            for sheet in result.get('sheets', []):
                props = sheet['properties']
                sheets.append({
                    'sheet_id': props['sheetId'],
                    'title': props['title'],
                    'index': props['index'],
                    'sheet_type': props.get('sheetType', 'GRID'),
                    'grid_properties': props.get('gridProperties', {}),
                })

            logger.info(f"Retrieved metadata for spreadsheet")
            return {
                "success": True,
                "spreadsheet_id": result['spreadsheetId'],
                "title": result['properties']['title'],
                "locale": result['properties'].get('locale'),
                "timezone": result['properties'].get('timeZone'),
                "sheets": sheets,
            }

        except HttpError as e:
            logger.error(f"Sheets API error: {e}")
            raise Exception(f"Failed to get sheet metadata: {str(e)}")


class BatchUpdateAction(BaseAction):
    """Batch update multiple cells in a Google Sheet."""

    @property
    def name(self) -> str:
        return "batch_update"

    @property
    def description(self) -> str:
        return "Update multiple ranges in one request"

    @property
    def parameters(self) -> List[ActionParameter]:
        return [
            ActionParameter("spreadsheet_id", "string", required=True, description="Spreadsheet ID", example="1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms"),
            ActionParameter("data", "array", required=True, description="Array of {range, values} objects", example=[{"range": "Sheet1!A1", "values": [["Value1"]]}, {"range": "Sheet1!B1", "values": [["Value2"]]}]),
        ]

    async def execute(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute batch update action."""
        try:
            service = self.connector.get_service()

            body = {
                'valueInputOption': 'USER_ENTERED',
                'data': params['data']
            }

            result = service.spreadsheets().values().batchUpdate(
                spreadsheetId=params['spreadsheet_id'],
                body=body
            ).execute()

            logger.info(f"Batch updated {len(params['data'])} ranges")
            return {
                "success": True,
                "spreadsheet_id": params['spreadsheet_id'],
                "total_updated_rows": result.get('totalUpdatedRows'),
                "total_updated_columns": result.get('totalUpdatedColumns'),
                "total_updated_cells": result.get('totalUpdatedCells'),
                "responses": result.get('responses', []),
            }

        except HttpError as e:
            logger.error(f"Sheets API error: {e}")
            raise Exception(f"Failed to batch update: {str(e)}")


# ==================== CONNECTOR ====================

@register_connector(ConnectorType.SHEETS)
class SheetsConnector(BaseConnector):
    """Google Sheets connector using OAuth 2.0."""

    def __init__(self, user_id: str, credentials: Dict[str, Any]):
        """Initialize Sheets connector."""
        super().__init__(user_id, credentials)
        self._service = None

    @property
    def connector_type(self) -> ConnectorType:
        return ConnectorType.SHEETS

    @property
    def display_name(self) -> str:
        return "Google Sheets"

    @property
    def requires_oauth(self) -> bool:
        return True

    def _initialize_actions(self):
        """Initialize all Sheets actions."""
        self._actions = {
            "read_sheet": ReadSheetAction(self),
            "write_row": WriteRowAction(self),
            "update_cell": UpdateCellAction(self),
            "create_sheet": CreateSheetAction(self),
            "delete_row": DeleteRowAction(self),
            "get_sheet_metadata": GetSheetMetadataAction(self),
            "batch_update": BatchUpdateAction(self),
        }

    def get_service(self):
        """Get Sheets API service."""
        if not self._service:
            raise Exception("Sheets service not initialized. Call connect() first.")
        return self._service

    async def connect(self) -> Tuple[bool, Optional[str]]:
        """Connect to Sheets API."""
        try:
            # Create credentials from stored OAuth tokens
            creds = Credentials(
                token=self.credentials.get('access_token'),
                refresh_token=self.credentials.get('refresh_token'),
                token_uri='https://oauth2.googleapis.com/token',
                client_id=self.credentials.get('client_id'),
                client_secret=self.credentials.get('client_secret'),
                scopes=['https://www.googleapis.com/auth/spreadsheets']
            )

            # Build service
            self._service = build('sheets', 'v4', credentials=creds)
            self.is_connected = True

            logger.info(f"Sheets connector connected for user {self.user_id}")
            return True, None

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Failed to connect Sheets: {e}")
            return False, str(e)

    async def disconnect(self) -> bool:
        """Disconnect from Sheets API."""
        self._service = None
        self.is_connected = False
        logger.info(f"Sheets connector disconnected for user {self.user_id}")
        return True

    async def test_connection(self) -> Tuple[bool, Optional[str]]:
        """Test Sheets connection."""
        try:
            # Try to connect first
            success, error = await self.connect()
            if not success:
                return False, error

            # We can't test without a specific spreadsheet ID
            # Just verify service is built successfully
            if self._service:
                logger.info("Sheets connection test successful")
                return True, None
            else:
                return False, "Service not initialized"

        except Exception as e:
            self.last_error = str(e)
            logger.error(f"Sheets connection test failed: {e}")
            return False, str(e)

    async def refresh_credentials(self) -> Tuple[bool, Optional[Dict]]:
        """Refresh OAuth credentials."""
        try:
            creds = Credentials(
                token=self.credentials.get('access_token'),
                refresh_token=self.credentials.get('refresh_token'),
                token_uri='https://oauth2.googleapis.com/token',
                client_id=self.credentials.get('client_id'),
                client_secret=self.credentials.get('client_secret'),
            )

            # Refresh token
            creds.refresh(None)

            # Return new credentials
            new_creds = {
                'access_token': creds.token,
                'refresh_token': creds.refresh_token,
                'client_id': self.credentials.get('client_id'),
                'client_secret': self.credentials.get('client_secret'),
            }

            logger.info(f"Sheets credentials refreshed for user {self.user_id}")
            return True, new_creds

        except Exception as e:
            logger.error(f"Failed to refresh Sheets credentials: {e}")
            return False, None
