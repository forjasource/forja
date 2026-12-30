import xbmc

from resources.lib.util import ajuste, log

ESPERA_INICIAL = 90
COMPROBAR_CADA = 3600


def poner_repo():
    from resources.lib import sistema
    from resources.lib.instalador import Entrada_Minima, Instalador, Silencioso
    from resources.lib.listas import GestorListas
    gestor = GestorListas()
    if gestor.estado.get('repo_puesta'):
        return
    if not sistema.detalles('repository.forja'):
        entrada = Entrada_Minima('repository.forja', 'Forja Repo',
                                 'https://forjasource.github.io/forja/repository.forja-1.0.0.zip')
        if not Instalador().instalar(entrada, progreso=Silencioso()).ok:
            return
    gestor.marcar('repo_puesta', 1)


def main():
    monitor = xbmc.Monitor()
    if monitor.waitForAbort(ESPERA_INICIAL):
        return
    try:
        poner_repo()
    except Exception as e:
        log('Servicio: no se pudo instalar Forja Repo: %r' % e)
    while not monitor.abortRequested():
        try:
            if ajuste('actualizar_en_segundo_plano', True):
                from resources.lib.listas import GestorListas
                gestor = GestorListas()
                for lid in gestor.pendientes(max(1, ajuste('horas_actualizar_listas', 24))):
                    if monitor.abortRequested():
                        return
                    try:
                        gestor.actualizar(lid)
                    except Exception as e:
                        log('Servicio: lista %s no actualizada (%s)' % (lid, e))
        except Exception as e:
            log('Servicio: %r' % e)
        try:
            if ajuste('mostrar_top_mundokodi', True):
                from resources.lib import tops
                tops.actualizar(tops.cargar_cache())
        except Exception as e:
            log('Servicio: top de Mundo Kodi: %r' % e)
        if monitor.waitForAbort(COMPROBAR_CADA):
            break


if __name__ == '__main__':
    main()
