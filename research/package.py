"""Package the tracked project, excluding local simulation caches."""
from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
from subprocess import check_output

folder = Path(__file__).resolve().parent.parent
files = check_output(['git', 'ls-files', '-z'], cwd=folder).decode().split('\0')
with ZipFile(folder.parent/'Poseidons-Wrath-GitHub.zip', 'w', ZIP_DEFLATED, compresslevel=4) as archive:
    for name in filter(None, files):
        archive.write(folder/name, Path('poseidons-wrath')/name)
