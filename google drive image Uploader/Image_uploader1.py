from pathlib import Path
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload


SCOPES = ["drive path"]

TOKEN_FILE = "token.pickle"

LOCAL_FOLDER = "local path"

DRIVE_FOLDER_ID = "drive id path"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}


def get_drive_service():
    creds = None
    token_path = Path(TOKEN_FILE)

    if token_path.exists():
        with open(token_path, "rb") as f:
            creds = pickle.load(f)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(CLIENT_SECRET_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "wb") as f:
            pickle.dump(creds, f)

    return build("drive", "v3", credentials=creds)


def get_existing_files(service):
    existing = set()
    page_token = None

    while True:
        response = service.files().list(
            q=f"'{DRIVE_FOLDER_ID}' in parents and trashed=false",
            fields="nextPageToken, files(name)",
            pageToken=page_token
        ).execute()

        for file in response.get("files", []):
            existing.add(file["name"])

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    return existing


def upload_image(service, image_path):
    media = MediaFileUpload(str(image_path), resumable=True)
    uploaded = service.files().create(
        body={"name": image_path.name, "parents": [DRIVE_FOLDER_ID]},
        media_body=media,
        fields="id"
    ).execute()
    return uploaded["id"]


def main():
    skipped = 0
    uploaded = 0
    service = get_drive_service()

    folder = Path(LOCAL_FOLDER)
    if not folder.exists():
        print(f"Folder not found!")
        exit()
    
    images = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS]
    if not images:
        print("No images found.")
        exit()

    print("Checking Drive for existing files...")
    existing = get_existing_files(service)

    for image in images:
        if image.name in existing:
            print(f"Already exists: {image.name}")
            skipped += 1
        else:
            file_id = upload_image(service, image)
            print(f"Uploaded New Image : {image.name}")
            uploaded += 1

    if uploaded == 0:
        print("All images are already uploaded.")
    else:
        print(f"Done: {uploaded} images uploaded, {skipped} images skipped")

if __name__ == "__main__":
    main()


