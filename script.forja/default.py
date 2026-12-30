import sys

import xbmc
import xbmcgui

from resources.lib import const
from resources.lib.util import T, ajuste, log, log_error


def abrir(elegir=False):
    from resources.lib import aviso, inicio
    from resources.lib.app import App

    app = App()
    if not aviso.pedir_aceptacion(app):
        return
    modo = inicio.elegir(app) if elegir else inicio.modo(app)
    if modo is None:
        return
    if modo == inicio.NORMAL:
        inicio.abrir_normal()
        return
    if modo == inicio.COMPLETA:
        from resources.lib import moderna
        if moderna.ejecutar(app):
            return
        xbmcgui.Dialog().notification(const.NOMBRE, T('moderna_fallo'), xbmcgui.NOTIFICATION_WARNING, 5000)
    from resources.lib import clasica
    clasica.ejecutar(app)


def accion(nombre):
    from resources.lib.app import App
    if nombre == 'elegir_interfaz':
        abrir(elegir=True)
        return
    if nombre == 'actualizar_forja':
        xbmc.executebuiltin('UpdateLocalAddons')
        xbmc.executebuiltin('UpdateAddonRepos')
        xbmcgui.Dialog().ok(const.NOMBRE, T('forja_via_repo', version=const.VERSION))
        return
    app = App()
    if nombre == 'actualizar_listas':
        app.actualizar_listas()
    elif nombre == 'copias':
        from resources.lib import copias
        app.cargar()
        copias.gestionar(app)
    elif nombre == 'limpiar_cache':
        app.gestor.limpiar()
        xbmcgui.Dialog().notification(const.NOMBRE, T('temporales_borrados'), xbmcgui.NOTIFICATION_INFO, 3000)
    elif nombre == 'restaurar_defecto':
        if xbmcgui.Dialog().yesno(T('l_restaurar'), T('restaurar_conf'), nolabel=T('cancelar'), yeslabel=T('si')):
            app.gestor.restaurar_defecto()
            xbmcgui.Dialog().notification(const.NOMBRE, T('defecto_restaurada'), xbmcgui.NOTIFICATION_INFO, 3000)
    else:
        log('Acción desconocida: %s' % nombre, xbmc.LOGWARNING)


if __name__ == '__main__':
    try:
        args = sys.argv[1:]
        if args and args[0] != 'abrir':
            accion(args[0])
        else:
            abrir()
    except Exception as e:
        import traceback
        log_error(traceback.format_exc())
        xbmcgui.Dialog().ok(const.NOMBRE, T('err_inesperado', detalle=str(e)[:150]))
