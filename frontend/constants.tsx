
import React from 'react';
import type { Application } from './types';
import { SlackIcon, GmailIcon, GoogleSheetsIcon } from './components/icons/AppIcons';

export const APPLICATIONS: Application[] = [
  {
    id: 'gmail',
    name: 'Gmail',
    logo: <GmailIcon />,
    endpoints: [
      { 
        id: 'gmail-send-email', 
        name: 'Send Email', 
        description: 'Send an email message', 
        parameters: { 
          to: 'recipient@example.com', 
          subject: 'Subject', 
          body: 'Email content',
          cc: 'cc@example.com',
          bcc: 'bcc@example.com'
        } 
      },
      { 
        id: 'gmail-read-inbox', 
        name: 'Read Inbox', 
        description: 'Retrieve inbox messages', 
        parameters: { 
          max_results: '10',
          include_spam_trash: 'false'
        } 
      },
      { 
        id: 'gmail-search-emails', 
        name: 'Search Emails', 
        description: 'Search emails by query', 
        parameters: { 
          query: 'is:unread',
          max_results: '10'
        } 
      },
      { 
        id: 'gmail-get-email-by-id', 
        name: 'Get Email By ID', 
        description: 'Retrieve specific email', 
        parameters: { 
          message_id: 'message_id_here'
        } 
      },
      { 
        id: 'gmail-delete-email', 
        name: 'Delete Email', 
        description: 'Delete an email', 
        parameters: { 
          message_id: 'message_id_here'
        } 
      },
      { 
        id: 'gmail-mark-as-read', 
        name: 'Mark as Read', 
        description: 'Mark email as read', 
        parameters: { 
          message_id: 'message_id_here'
        } 
      },
      { 
        id: 'gmail-mark-as-unread', 
        name: 'Mark as Unread', 
        description: 'Mark email as unread', 
        parameters: { 
          message_id: 'message_id_here'
        } 
      },
    ],
  },
  {
    id: 'slack',
    name: 'Slack',
    logo: <SlackIcon />,
    endpoints: [
      { 
        id: 'slack-post-message', 
        name: 'Post Message', 
        description: 'Post message to channel', 
        parameters: { 
          channel: '#general', 
          text: 'Hello from Unified API!',
          thread_ts: ''
        } 
      },
      { 
        id: 'slack-send-dm', 
        name: 'Send DM', 
        description: 'Send direct message to user', 
        parameters: { 
          user_id: 'U1234567890', 
          text: 'Hello!'
        } 
      },
      { 
        id: 'slack-list-channels', 
        name: 'List Channels', 
        description: 'List available channels', 
        parameters: { 
          exclude_archived: 'true'
        } 
      },
      { 
        id: 'slack-get-channel-history', 
        name: 'Get Channel History', 
        description: 'Retrieve channel message history', 
        parameters: { 
          channel: 'C1234567890',
          limit: '100'
        } 
      },
      { 
        id: 'slack-upload-file', 
        name: 'Upload File', 
        description: 'Upload file to channel', 
        parameters: { 
          channels: 'C1234567890',
          file_content: 'File content here',
          filename: 'document.txt',
          title: 'My File'
        } 
      },
      { 
        id: 'slack-create-channel', 
        name: 'Create Channel', 
        description: 'Create new channel', 
        parameters: { 
          name: 'new-channel',
          is_private: 'false'
        } 
      },
      { 
        id: 'slack-get-user-info', 
        name: 'Get User Info', 
        description: 'Get user information', 
        parameters: { 
          user_id: 'U1234567890'
        } 
      },
    ],
  },
  {
    id: 'sheets',
    name: 'Google Sheets',
    logo: <GoogleSheetsIcon />,
    endpoints: [
      { 
        id: 'sheets-read-sheet', 
        name: 'Read Sheet', 
        description: 'Read data from sheet', 
        parameters: { 
          spreadsheet_id: 'your-spreadsheet-id', 
          range: 'Sheet1!A1:D10'
        } 
      },
      { 
        id: 'sheets-write-row', 
        name: 'Write Row', 
        description: 'Append row to sheet', 
        parameters: { 
          spreadsheet_id: 'your-spreadsheet-id', 
          range: 'Sheet1!A1',
          values: '["Value1", "Value2", "Value3"]'
        } 
      },
      { 
        id: 'sheets-update-cell', 
        name: 'Update Cell', 
        description: 'Update specific cell', 
        parameters: { 
          spreadsheet_id: 'your-spreadsheet-id', 
          range: 'Sheet1!A1',
          value: 'New Value'
        } 
      },
      { 
        id: 'sheets-create-sheet', 
        name: 'Create Sheet', 
        description: 'Create new spreadsheet', 
        parameters: { 
          title: 'New Spreadsheet'
        } 
      },
      { 
        id: 'sheets-delete-row', 
        name: 'Delete Row', 
        description: 'Delete specific row', 
        parameters: { 
          spreadsheet_id: 'your-spreadsheet-id', 
          sheet_id: '0',
          row_index: '1'
        } 
      },
      { 
        id: 'sheets-get-sheet-metadata', 
        name: 'Get Sheet Metadata', 
        description: 'Get sheet information', 
        parameters: { 
          spreadsheet_id: 'your-spreadsheet-id'
        } 
      },
      { 
        id: 'sheets-batch-update', 
        name: 'Batch Update', 
        description: 'Batch update operations', 
        parameters: { 
          spreadsheet_id: 'your-spreadsheet-id',
          requests: '[]'
        } 
      },
    ],
  },
];

// Map endpoint IDs to backend action names
export const ENDPOINT_TO_ACTION_MAP: Record<string, string> = {
  // Gmail
  'gmail-send-email': 'send_email',
  'gmail-read-inbox': 'read_inbox',
  'gmail-search-emails': 'search_emails',
  'gmail-get-email-by-id': 'get_email_by_id',
  'gmail-delete-email': 'delete_email',
  'gmail-mark-as-read': 'mark_as_read',
  'gmail-mark-as-unread': 'mark_as_unread',
  
  // Slack
  'slack-post-message': 'post_message',
  'slack-send-dm': 'send_dm',
  'slack-list-channels': 'list_channels',
  'slack-get-channel-history': 'get_channel_history',
  'slack-upload-file': 'upload_file',
  'slack-create-channel': 'create_channel',
  'slack-get-user-info': 'get_user_info',
  
  // Sheets
  'sheets-read-sheet': 'read_sheet',
  'sheets-write-row': 'write_row',
  'sheets-update-cell': 'update_cell',
  'sheets-create-sheet': 'create_sheet',
  'sheets-delete-row': 'delete_row',
  'sheets-get-sheet-metadata': 'get_sheet_metadata',
  'sheets-batch-update': 'batch_update',
};
