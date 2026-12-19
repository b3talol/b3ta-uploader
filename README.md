# b3ta-uploader

Upload files to the [b3ta.lol](https://b3ta.lol) file host from a terminal and get the `y.b3ta.lol` link back. Same API as the ShareX config.

## Install (Windows, macOS, Linux)
You need [Python 3.8+](https://python.org) (tick "Add Python to PATH" on Windows).

```bash
pip install git+https://github.com/b3talol/b3ta-uploader
```

## Use
Type `b3ta` in a terminal. A menu opens:

```
  b3ta.lol uploader   [key saved]

  1  Set / change my API key
  2  Upload a file
  3  My last links
  0  Quit
```

1. **Set your key**: Dashboard > Files > *Make an upload key*, paste it in option 1. It is checked on b3ta.lol and saved on your computer (`%APPDATA%\b3ta` on Windows, `~/.config/b3ta` elsewhere). Keep it private.
2. **Upload**: option 2, then type or drag the path of your screenshot. You get the `y.b3ta.lol` link, copied to your clipboard.
3. **Shortcut**: `b3ta screenshot.png` uploads straight away with the saved key.

## Single scripts (no install)
`b3ta-upload.sh` (bash + curl) and `b3ta-upload.ps1` (PowerShell) read the key from the `B3TA_KEY` variable.

```bash
B3TA_KEY=b3ta_xxxx ./b3ta-upload.sh screenshot.png
```

## API
`POST https://b3ta.lol/api/files/upload?name=<filename>` with header `Authorization: Bearer <key>` and the raw file as body. Success returns JSON with `url`; errors return JSON with `error`. Size limit per file: 20 MB (free) / 90 MB (Premium); files count toward your storage.

Only certain file types are accepted (the error message lists them).

Terms: https://b3ta.lol/terms — only upload files you have the right to share.

MIT licence.
