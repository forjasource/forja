import os
import xml.etree.ElementTree as ET

from . import repos, sistema
from .util import log, version_mayor

PUNTOS_BINARIOS = ('pvrclient', 'inputstream', 'kodi.vfs', 'audiodecoder', 'audioencoder', 'imagedecoder',
                   'peripheral', 'gameclient', 'visualization', 'screensaver.binary')


def _es_binario(nodo):
    for ext in nodo.findall('extension'):
        punto = ext.get('point') or ''
        if any(a.startswith('library_') for a in ext.attrib):
            return True
        if any(p in punto for p in PUNTOS_BINARIOS[:-2]):
            return True
        plataforma = (ext.findtext('platform') or 'all').split()
        if 'all' not in plataforma:
            return True
    return False


def _compatible(nodo):
    for imp in nodo.findall('requires/import'):
        if imp.get('addon') == 'xbmc.python' and imp.get('version'):
            return not version_mayor('3.0.0', imp.get('version'))
    return True


class Buscador:
    def __init__(self):
        self._indices = {}

    def _leer(self, url, comprimido, chk):
        if url not in self._indices:
            try:
                self._indices[url] = ET.fromstring(repos.leer_indice(url, comprimido, chk))
            except Exception as e:
                log('Índice no disponible %s: %s' % (url, e))
                return None
        return self._indices[url]

    def _en_repo(self, repo_id, addon_id):
        det = sistema.detalles(repo_id)
        if not det or not det.get('path'):
            return None
        try:
            raiz = ET.parse(os.path.join(det['path'], 'addon.xml')).getroot()
        except (OSError, ET.ParseError):
            return None
        mejor = None
        for url, comprimido, chk, datos in repos.directorios(raiz):
            indice = self._leer(url, comprimido, chk)
            if indice is None or not datos:
                continue
            for a in indice.findall('addon'):
                ver = a.get('version', '')
                if a.get('id') != addon_id or not ver or not _compatible(a):
                    continue
                if mejor and not version_mayor(ver, mejor[0]):
                    continue
                if _es_binario(a):
                    return None
                ruta = ''
                for ext in a.findall('extension'):
                    ruta = (ext.findtext('path') or '').strip() or ruta
                ruta = ruta or '%s/%s-%s.zip' % (addon_id, addon_id, ver)
                mejor = (ver, datos.rstrip('/') + '/' + ruta.lstrip('/'))
        return mejor

    def buscar(self, addon_id, preferido=None):
        if preferido:
            hallado = self._en_repo(preferido, addon_id)
            if hallado:
                return hallado
        mejor = None
        for rid, info in sistema.instalados().items():
            if info.get('type') != 'xbmc.addon.repository' or not info.get('enabled', True):
                continue
            hallado = self._en_repo(rid, addon_id)
            if hallado and (not mejor or version_mayor(hallado[0], mejor[0])):
                mejor = hallado
        return mejor
