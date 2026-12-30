import hashlib
import json
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
ADDONS = ('repository.forja', 'script.forja')
IGNORAR = {'__pycache__', '.DS_Store', 'Thumbs.db'}


def empaquetar(carpeta, destino):
    with zipfile.ZipFile(destino, 'w') as z:
        for f in sorted(carpeta.rglob('*'), key=lambda p: p.relative_to(RAIZ).as_posix()):
            rel = f.relative_to(RAIZ)
            if not f.is_file() or IGNORAR & set(rel.parts) or f.suffix in ('.pyc', '.pyo'):
                continue
            info = zipfile.ZipInfo(rel.as_posix(), (2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, f.read_bytes())


def main():
    for viejo in list(RAIZ.glob('*.zip')) + list(RAIZ.glob('*.zip.sha256')):
        viejo.unlink()
    shutil.rmtree(RAIZ / 'zips', ignore_errors=True)
    nodos, enlaces = [], []
    for aid in ADDONS:
        carpeta = RAIZ / aid
        nodo = ET.fromstring((carpeta / 'addon.xml').read_bytes())
        ver = nodo.get('version')
        assert nodo.get('id') == aid, aid
        ruta = RAIZ / ('%s-%s.zip' % (aid, ver))
        empaquetar(carpeta, ruta)
        sha = hashlib.sha256(ruta.read_bytes()).hexdigest()
        ruta.with_name(ruta.name + '.sha256').write_bytes(sha.encode())
        meta = nodo.find("extension[@point='xbmc.addon.metadata']")
        ET.SubElement(meta, 'path').text = ruta.name
        nodos.append(ET.tostring(nodo, encoding='unicode').strip())
        enlaces.append(ruta.name)
        if aid == 'script.forja':
            (RAIZ / 'forja.json').write_bytes(json.dumps(
                {'version': ver, 'sha256': sha, 'notas': 'Nueva versión de Forja.'},
                ensure_ascii=False, indent=2).encode('utf-8'))
        print(ruta.name)
    datos = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n%s\n</addons>\n'
             % '\n'.join(nodos)).encode('utf-8')
    ET.fromstring(datos)
    (RAIZ / 'addons.xml').write_bytes(datos)
    (RAIZ / 'addons.xml.md5').write_bytes(hashlib.md5(datos).hexdigest().encode())
    (RAIZ / 'index.html').write_bytes(
        ('<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>Forja</title></head><body>\n%s</body></html>\n'
         % ''.join('<a href="%s">%s</a><br>\n' % (n, n) for n in enlaces)).encode())


if __name__ == '__main__':
    main()
