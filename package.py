from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
folder=Path(__file__).resolve().parent
with ZipFile(folder.parent/'Poseidons-Wrath-GitHub.zip','w',ZIP_DEFLATED,compresslevel=4)as archive:
 for p in sorted(folder.rglob('*')):
  if not p.is_file()or '__pycache__' in p.parts or p.name in ('simulate','extra.py','preview.py','.DS_Store')or 'site'in p.parts or '.git'in p.parts:continue
  archive.write(p,Path('poseidons-wrath')/p.relative_to(folder))
