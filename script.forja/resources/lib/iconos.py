import os

from . import const

_KODI = {
    'addon': 'addon', 'addonvideo': 'video', 'addonmusic': 'musica', 'addonpicture': 'imagenes',
    'addongame': 'juegos', 'addonprogram': 'programas', 'addonservice': 'servicios', 'addonskin': 'skins',
    'addonrepository': 'repositorios', 'addonlanguage': 'idiomas', 'addonpvrclient': 'tv',
    'addonvisualization': 'visualizaciones', 'addonscreensaver': 'salvapantallas', 'addonweather': 'tiempo',
    'addonlibrary': 'utilidades', 'addoninfoprovider': 'scrapers', 'addonsubtitles': 'subtitulos',
    'addonsearch': 'todos', 'addonsrecentlyupdated': 'top', 'addonsinstalled': 'instalados',
    'addonsupdates': 'actualizar', 'network': 'url', 'folder': 'archivo', 'addsource': 'crear',
}

ACCIONES = {
    'instalar': 'instalar', 'actualizar': 'actualizar', 'reinstalar': 'reinstalar', 'buscar_act': 'actualizar',
    'abrir': 'abrir', 'ajustes': 'ajustes', 'activar': 'activar', 'desactivar': 'desactivar',
    'desinstalar': 'desinstalar', 'info': 'info', 'quitar_lista': 'quitar', 'usar_skin': 'skins',
}


def ruta(nombre):
    return os.path.join(const.RUTA, 'resources', 'media', 'iconos', nombre + '.png')


def arte(valor):
    v = valor or ''
    if v.startswith('Default') and v.endswith('.png'):
        return ruta(_KODI.get(v[7:-4].lower(), 'addon'))
    return v or ruta('addon')


def item(etiqueta, icono, detalle=''):
    import xbmcgui
    li = xbmcgui.ListItem(etiqueta, detalle)
    li.setArt({'icon': ruta(icono), 'thumb': ruta(icono)})
    return li
