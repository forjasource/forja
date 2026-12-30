import sys
from urllib.parse import parse_qsl, urlencode

import xbmc
import xbmcgui
import xbmcplugin

from resources.lib import const, iconos
from resources.lib.util import T, ajuste, log_error

BASE = 'plugin://%s/' % const.ID


def url(**kw):
    return BASE + '?' + urlencode(kw)


def anadir(handle, texto, destino, carpeta=False, icono='', label2='', desc='', menu=None):
    li = xbmcgui.ListItem(texto, label2)
    li.setArt({'icon': iconos.arte(icono), 'thumb': iconos.arte(icono)})
    if desc:
        li.setProperty('Addon.Description', desc)
        li.getVideoInfoTag().setPlot(desc)
    if menu:
        li.addContextMenuItems(menu)
    xbmcplugin.addDirectoryItem(handle, destino, li, carpeta)


def raiz(handle, app):
    anadir(handle, T('cl_buscar'), url(a='buscar'), icono=iconos.ruta('buscar'))
    for c in app.categorias():
        anadir(handle, '%s (%d)' % (c['nombre'], c['total']), url(a='cat', id=c['id']), True, c['icono'])
    n = len(app.actualizables())
    if n:
        anadir(handle, T('a_actualizar_todo', n=n), url(a='act_todo'), icono=iconos.ruta('actualizar'))
    anadir(handle, T('b_mas'), url(a='mas'), True, iconos.ruta('mas'))


def mas(handle, app):
    for accion, icono, texto in (('lote', 'varios', T('cl_lote')),
                                 ('lista', 'listas', T('cl_lista', nombre=app.nombre_lista)),
                                 ('gestionar', 'gestionar', T('gestionar_listas')),
                                 ('actualizar', 'actualizar', T('cl_actualizar')),
                                 ('copias', 'copias', T('cl_copias')),
                                 ('interfaz', 'interfaz', T('b_interfaz')),
                                 ('ajustes', 'ajustes', T('cl_ajustes'))):
        anadir(handle, texto, url(a=accion), icono=iconos.ruta(icono))


def categoria(handle, app, cid, busqueda=''):
    from resources.lib.app import CAT_ACTUALIZAR, CAT_INSTALADOS, CAT_PACKS
    app.categoria, app.busqueda = cid, busqueda
    if cid == CAT_PACKS and not busqueda:
        for p in app.packs_visibles():
            anadir(handle, p['nombre'], url(a='pack', id=p['id']), icono=iconos.arte(p['icono']),
                   label2=T('pack_desc', n=len(p['addons'])), desc=p['descripcion'])
        return
    if cid in (CAT_INSTALADOS, CAT_ACTUALIZAR):
        app.comprobar_repos()
    for e in app.entradas_visibles():
        est, _ = app.estado(e)
        texto = app.nombre_visible(e)
        if est != 'no_instalado':
            texto += '  [%s]' % app.texto_estado(est)
        anadir(handle, texto, url(a='entrada', id=e.id), icono=app.icono(e), label2=app.texto_estado(est),
               desc=app.desc.rapido(e, app.instalados.get(e.id)) or e.descripcion,
               menu=[(T('a_info'), 'RunPlugin(%s)' % url(a='info', id=e.id)),
                     (T('b_mas'), 'RunPlugin(%s)' % url(a='opciones', id=e.id))])


def orden(accion, params, app):
    from resources.lib import copias, gestion
    from resources.lib.app import CAT_TODOS
    if accion in ('entrada', 'info', 'opciones'):
        e = app.lista.por_id(params.get('id'))
        if e is None:
            return False
        if accion == 'info':
            app.mostrar_info(e)
            return False
        return app.menu_contextual(e) if accion == 'opciones' else app.pulsar(e)
    if accion == 'pack':
        p = next((p for p in app.lista.packs if p['id'] == params.get('id')), None)
        return bool(p) and app.instalar_pack(p)
    if accion == 'buscar':
        texto = xbmcgui.Dialog().input(T('buscar_titulo'), type=xbmcgui.INPUT_ALPHANUM).strip()
        if texto:
            xbmc.executebuiltin('Container.Update(%s)' % url(a='cat', id=CAT_TODOS, q=texto))
        return False
    if accion == 'act_todo':
        return app.actualizar_todo()
    if accion == 'lote':
        ents = sorted((e for e in app.entradas if app.estado(e)[0] in ('no_instalado', 'actualizable')),
                      key=lambda e: e.nombre.lower())
        if not ents:
            xbmcgui.Dialog().ok(const.NOMBRE, T('nada_que_instalar'))
            return False
        sel = xbmcgui.Dialog().multiselect(T('lote_titulo'), [e.nombre for e in ents])
        return bool(sel) and app.instalar_varios([ents[i] for i in sel])
    if accion == 'lista':
        return gestion.elegir_lista(app)
    if accion == 'gestionar':
        return gestion.gestionar_listas(app)
    if accion == 'copias':
        return copias.gestionar(app)
    if accion == 'actualizar':
        app.actualizar_listas()
        return True
    if accion == 'interfaz':
        xbmc.executebuiltin('RunScript(%s,elegir_interfaz)' % const.ID)
        return False
    if accion == 'ajustes':
        const.ADDON.openSettings()
        return True
    return False


def main():
    handle = int(sys.argv[1])
    params = dict(parse_qsl(sys.argv[2][1:]))
    from resources.lib import aviso
    from resources.lib.app import App
    from resources.lib.inicio import NORMAL, abrir_normal
    app = App()
    listo = aviso.aceptado(app) and app.gestor.estado.get('interfaz') and ajuste('modo_ui', 0) == NORMAL
    if not listo:
        if handle >= 0:
            xbmcplugin.endOfDirectory(handle, succeeded=False)
        xbmc.executebuiltin('RunScript(%s,abrir)' % const.ID)
        return
    app.cargar()
    accion = params.get('a', '')
    if accion in ('', 'cat', 'mas'):
        if handle < 0:
            abrir_normal()
            return
        if accion == 'mas':
            mas(handle, app)
        elif accion:
            categoria(handle, app, params.get('id', ''), params.get('q', ''))
        else:
            raiz(handle, app)
        xbmcplugin.endOfDirectory(handle, cacheToDisc=False)
        return
    if handle >= 0:
        xbmcplugin.endOfDirectory(handle, succeeded=False)
    if orden(accion, params, app):
        xbmc.executebuiltin('Container.Refresh')


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        import traceback
        log_error(traceback.format_exc())
        xbmcgui.Dialog().ok(const.NOMBRE, T('err_inesperado', detalle=str(e)[:150]))
