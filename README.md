# Smart File Organizer

A small Python command-line tool that sorts supported files into folders by type. It only checks files directly inside the selected folder; it does not recurse into subfolders.

## Supported file types

| Folder | Extensions |
|---|---|
| `Images` | `.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.webp` |
| `Documents` | `.pdf`, `.doc`, `.docx`, `.txt`, `.rtf`, `.odt` |
| `Videos` | `.mp4`, `.mkv`, `.mov`, `.avi`, `.webm` |
| `Audio` | `.mp3`, `.wav`, `.flac`, `.m4a`, `.aac` |
| `Archives` | `.zip`, `.tar`, `.gz`, `.7z`, `.rar` |

Extensions are matched without regard to case. Files with other extensions are left in place. If a destination file already exists, the tool adds a numbered suffix instead of replacing it.

## Run

Python 3.10 or newer is required. No third-party packages are needed.

Preview the current folder (the default):

```powershell
python organizer.py
```

Preview a specific folder:

```powershell
python organizer.py C:\Users\YourName\Downloads
```

Apply the displayed moves only after checking the preview:

```powershell
python organizer.py C:\Users\YourName\Downloads --apply
```

## Run tests

```powershell
python -m unittest discover -s tests -v
```
