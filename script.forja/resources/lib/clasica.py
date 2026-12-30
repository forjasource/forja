import xbmc
import xbmcgui

from . import const, copias, gestion, iconos
from .app import CAT_INSTALADOS, CAT_PACKS, CAT_TODOS
from .util import T

D = xbmcgui.Dialog


def elegir(titulo, opciones, pos=-1):
    items = [iconos.item(texto, icono, detalle) for _, icono, texto, detalle in opciones]
    i = D().select(titulo, items, useDetails=True, preselect=pos)
    return (i, opciones[i][0]) if i >= 0 else (-1, None)


def ejecutar(app):
    app.cargar()
    app.comprobar_repos(solo_cache=True)
    pos = 0
    while True:
        ops = [('explorar', 'todos', T('b_explorar'), T('b_explorar_d', n=len(app.entradas))),
               ('buscar', 'buscar', T('cl_buscar'), T('b_buscar_d')),
               ('instalados', 'instalados', T('b_mios'), T('b_mios_d'))]
        n = len(app.actualizables())
        if n:
            ops.append(('act_todo', 'actualizar', T('a_actualizar_todo', n=n), ''))
        ops.append(('mas', 'mas', T('b_mas'), T('b_mas_d')))
        pos, clave = elegir('%s - %s' % (const.NOMBRE, app.nombre_lista), ops, pos)
        if clave is None:
            return
        app.busqueda, app.categoria = '', CAT_TODOS
        if clave == 'explorar':
            _explorar(app)
        elif clave == 'buscar':
            txt = D().input(T('buscar_titulo'), type=xbmcgui.INPUT_ALPHANUM).strip()
            if txt:
                app.busqueda = txt
                _listar(app)
        elif clave == 'instalados':
            xbmc.executebuiltin('ActivateWindow(busydialognocancel)')
            try:
                app.comprobar_repos()
            finally:
                xbmc.executebuiltin('Dialog.Close(busydialognocancel)')
            app.categoria = CAT_INSTALADOS
            _listar(app)
        elif clave == 'act_todo':
            app.actualizar_todo()
            app.refrescar_instalados()
        elif clave == 'mas' and _mas(app):
            return


def _mas(app):
    ops = [('lote', 'varios', T('cl_lote'), ''),
           ('lista', 'listas', T('cl_lista', nombre=app.nombre_lista), ''),
           ('gestionar', 'gestionar', T('gestionar_listas'), T('gestionar_desc')),
           ('actualizar', 'actualizar', T('cl_actualizar'), ''),
           ('copias', 'copias', T('cl_copias'), ''),
           ('interfaz', 'interfaz', T('b_interfaz'), ''),
           ('ajustes', 'ajustes', T('cl_ajustes'), '')]
    _, clave = elegir(T('b_mas'), ops)
    if clave == 'lote':
        _lote(app)
    elif clave == 'lista':
        if gestion.elegir_lista(app):
            app.cargar()
    elif clave == 'gestionar':
        if gestion.gestionar_listas(app):
            app.cargar()
    elif clave == 'actualizar':
        app.actualizar_listas()
    elif clave == 'copias':
        copias.gestionar(app)
        app.refrescar_instalados()
    elif clave == 'interfaz':
        xbmc.executebuiltin('RunScript(%s,elegir_interfaz)' % const.ID)
        return True
    elif clave == 'ajustes':
        const.ADDON.openSettings()
        app.cargar()
    return False


def _explorar(app):
    if not app.top_vigente():
        xbmc.executebuiltin('ActivateWindow(busydialognocancel)')
        try:
            app.actualizar_top()
        finally:
            xbmc.executebuiltin('Dialog.Close(busydialognocancel)')
    pos = 0
    while True:
        cats = [c for c in app.categorias() if c['id'] != CAT_INSTALADOS]
        items = []
        for c in cats:
            li = xbmcgui.ListItem(c['nombre'], T('n_addons', n=c['total']))
            li.setArt({'icon': c['icono'], 'thumb': c['icono']})
            items.append(li)
        pos = D().select(T('cl_categorias'), items, useDetails=True, preselect=pos)
        if pos < 0:
            return
        app.categoria = cats[pos]['id']
        if app.categoria == CAT_PACKS:
            _packs(app)
        else:
            _listar(app)


def _listar(app):
    pos = 0
    while True:
        ents = app.entradas_visibles()
        if not ents:
            D().ok(const.NOMBRE, app.aviso_vacio() if not app.busqueda else T('sin_resultados'))
            return
        items = []
        for e in ents:
            est, info = app.estado(e)
            li = xbmcgui.ListItem(app.nombre_visible(e), app.texto_estado(est) + (' - v' + info['version'] if info else ''))
            ic = app.icono(e)
            li.setArt({'icon': ic, 'thumb': ic})
            items.append(li)
        pos = D().select('%s - %s' % (app.etiqueta_filtro(), T('n_addons', n=len(ents))), items,
                         preselect=pos, useDetails=True)
        if pos < 0:
            return
        app.menu_contextual(ents[pos])


def _packs(app):
    while True:
        packs = app.packs_visibles()
        items = []
        for p in packs:
            li = xbmcgui.ListItem(p['nombre'], T('pack_desc', n=len(p['addons'])))
            li.setArt({'icon': iconos.arte(p['icono']), 'thumb': iconos.arte(p['icono'])})
            items.append(li)
        i = D().select(T('c_packs'), items, useDetails=True)
        if i < 0:
            return
        app.instalar_pack(packs[i])


def _lote(app):
    app.categoria = CAT_TODOS
    ents = [e for e in app.entradas if app.estado(e)[0] in ('no_instalado', 'actualizable')]
    ents.sort(key=lambda e: e.nombre.lower())
    if not ents:
        D().ok(const.NOMBRE, T('nada_que_instalar'))
        return
    sel = D().multiselect(T('lote_titulo'), ['%s  [%s]' % (e.nombre, app.lista.nombre_categoria(e.categoria))
                                            for e in ents])
    if sel:
        app.instalar_varios([ents[i] for i in sel])
