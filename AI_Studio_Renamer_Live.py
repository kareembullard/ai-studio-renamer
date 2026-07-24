# 🚦 Prerequisites:
# - Install Google API Python Client (`pip install --upgrade google-api-python-client google-auth-httplib2 google-auth-oauthlib`)
# - Create a Service Account in your Google Cloud project.
# - Download the JSON key file for the service account and save it as 'credentials.json'.
# - Share your target Google Drive folder with the service account's email address (give it "Editor" permissions).

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from google.oauth2 import service_account
from pathlib import Path
from datetime import datetime, timedelta, timezone

# --- Configuration ---
SCOPES = ['https://www.googleapis.com/auth/drive']
SERVICE_ACCOUNT_FILE = 'credentials.json'
FOLDER_ID = '1_ZYjyLdAlzAtF1qKy1rZo9oDrPhQltKI' # Your target folder ID
DRY_RUN = False  # Set to False to perform actual renaming
MAX_TIME_DIFFERENCE_MINUTES = 10 # Only link files created within this time window

# --- Authentication ---
try:
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('drive', 'v3', credentials=creds)
except FileNotFoundError:
    print(f"ERROR: Service account file not found at '{SERVICE_ACCOUNT_FILE}'. Please follow prerequisites.")
    exit()

def get_all_files(folder_id):
    """
    Fetches all files from a folder, handling pagination.
    """
    all_files = []
    page_token = None
    while True:
        try:
            results = service.files().list(
                q=f"'{folder_id}' in parents and trashed = false",
                fields="nextPageToken, files(id, name, mimeType, modifiedTime)",
                orderBy="modifiedTime",
                pageSize=100, # Fetch up to 100 per request
                pageToken=page_token
            ).execute()
            
            all_files.extend(results.get('files', []))
            page_token = results.get('nextPageToken')
            if not page_token:
                break
        except HttpError as error:
            print(f"An error occurred while fetching files: {error}")
            return [] # Return empty list on error
            
    print(f"Found {len(all_files)} files in the folder.")
    return all_files

def is_braindump_audio(filename):
    """Checks if a file is a braindump audio file."""
    return filename.lower().endswith('.m4a') and 'braindump' in filename.lower()

def parse_time(time_str):
    """Converts Google Drive's time string to a timezone-aware datetime object."""
    return datetime.fromisoformat(time_str.replace('Z', '+00:00'))

def main():
    if DRY_RUN:
        print("--- RUNNING IN DRY RUN MODE. NO FILES WILL BE RENAMED. ---")

    files = get_all_files(FOLDER_ID)
    if not files:
        return

    for i, file in enumerate(files):
        if is_braindump_audio(file['name']):
            # Check the next file in chronological order
            if i + 1 < len(files):
                next_file = files[i+1]
                
                # More robust logic: check mimeType AND time difference
                audio_time = parse_time(file['modifiedTime'])
                next_file_time = parse_time(next_file['modifiedTime'])
                time_diff = next_file_time - audio_time
                
                if not next_file['mimeType'].startswith('audio/') and time_diff <= timedelta(minutes=MAX_TIME_DIFFERENCE_MINUTES):
                    # Use pathlib to safely get the name without the extension
                    new_name = Path(file['name']).stem
                    
                    print(f"\n[Match Found]")
                    print(f"  Audio File: '{file['name']}' (Modified: {audio_time})")
                    print(f"  Target File: '{next_file['name']}' (Modified: {next_file_time})")
                    print(f"  Time Difference: {time_diff}")
                    print(f"  Action: Renaming '{next_file['name']}' to '{new_name}'")

                    if not DRY_RUN:
                        try:
                            service.files().update(
                                fileId=next_file['id'],
                                body={'name': new_name}
                            ).execute()
                            print("  SUCCESS: File renamed.")
                        except HttpError as error:
                            print(f"  ERROR: Could not rename file. Reason: {error}")
    
    print("\n--- Script finished. ---")

if __name__ == '__main__':
    main()