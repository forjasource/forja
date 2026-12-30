import xbmc
import xbmcaddon
import xbmcgui

from . import const
from .util import T, ajuste, log

COMPLETA, BASICA, NORMAL = 0, 1, 2


def elegir(app):
    opciones = ((BASICA, 'int_basica'), (NORMAL, 'int_normal'), (COMPLETA, 'int_completa'))
    items = [xbmcgui.ListItem(T(clave), T(clave + '_d')) for _, clave in opciones]
    modos = [m for m, _ in opciones]
    previo = ajuste('modo_ui', COMPLETA)
    i = xbmcgui.Dialog().select(T('int_titulo'), items, useDetails=True,
                                preselect=modos.index(previo) if previo in modos else 2)
    if i < 0:
        return None
    try:
        adn = xbmcaddon.Addon()
        try:
            adn.getSettings().setInt('modo_ui', modos[i])
        except AttributeError:
            adn.setSettingInt('modo_ui', modos[i])
    except Exception as e:
        log('No se pudo guardar la interfaz elegida: %r' % e, xbmc.LOGWARNING)
        return modos[i]
    app.gestor.marcar('interfaz', 1)
    return modos[i]


def modo(app):
    if app.gestor.estado.get('interfaz'):
        return ajuste('modo_ui', COMPLETA)
    return elegir(app)


def abrir_normal():
    base = 'plugin://%s/' % const.ID
    if not xbmc.getCondVisibility('Window.IsActive(programs)'):
        xbmc.executebuiltin('ActivateWindow(Programs,%s,return)' % base)
    elif not xbmc.getInfoLabel('Container.FolderPath').startswith(base):
        xbmc.executebuiltin('Container.Update(%s)' % base)
