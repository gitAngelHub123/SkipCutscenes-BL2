# Saltar cinemáticas (Skip Cutscenes) - Borderlands 2
# Adelanta la cinemática (secuencia Matinee) hasta el final, para que igual pasen sus eventos.
# MIT License (c) 2026 Angel - ver LICENSE
# Anota en registro.txt solo las escenas saltadas.
from pathlib import Path

import unrealsdk
from mods_base import build_mod, BoolOption, SpinnerOption, hook, get_pc, keybind
from unrealsdk.hooks import Type

REGISTRO = Path(__file__).parent / "registro.txt"


def log(t):
    try:
        with open(REGISTRO, "a", encoding="utf-8") as f:
            f.write(str(t) + "\n")
    except Exception:
        pass


op_auto = BoolOption("Saltar solas", False,
                     description="Encendido: las cinemáticas se saltan solas, sin apretar la tecla.")


def _en_curso():
    """Secuencias Matinee que se están reproduciendo ahora."""
    res = []
    for s in unrealsdk.find_all("SeqAct_Interp", exact=False):
        try:
            if s.bIsPlaying and s.InterpData is not None:
                res.append(s)
        except Exception:
            pass
    return res


def _cinematica_activa(pc):
    try:
        return bool(pc.bCinematicMode)
    except Exception:
        return False


def saltar(motivo):
    pc = get_pc()
    secs = _en_curso()   # lista local: se libera al terminar, no se guarda nada
    n = 0
    for s in secs:
        try:
            largo = s.InterpData.InterpLength
            pos = s.Position
            if s.bLooping or largo <= 0:
                continue
            # solo escenas de cine: las que están en modo cinemático o son largas
            if not _cinematica_activa(pc) and largo < 3:
                continue
            s.SetPosition(largo - 0.01, False)   # sin saltar: se disparan los eventos del camino
            n += 1
            log("Saltada (" + motivo + "): " + s._path_name() + " " + str(round(pos, 1)) + "/" + str(round(largo, 1)) + " s")
        except Exception as e:
            log("  error " + str(e))
    return n


@keybind("Saltar cinemática", "BackSpace", description="Salta la cinemática que se está viendo.")
def _tecla():
    saltar("tecla")


_proximo = 0.0
_saltada = False


@hook("WillowGame.WillowPlayerController:PlayerTick", Type.POST)
def _tick(obj, args, ret, fn):
    global _proximo, _saltada
    if not op_auto.value:
        return
    pc = get_pc()
    if pc is None or obj != pc:
        return
    try:
        t = pc.WorldInfo.TimeSeconds
    except Exception:
        return
    if _proximo - t > 5:
        _proximo = 0.0
    if t < _proximo:
        return
    _proximo = t + 0.5
    if _cinematica_activa(pc):
        if not _saltada:
            _saltada = True
            saltar("auto")
    else:
        _saltada = False


def _textos(ingles):
    op_auto.display_name = "Skip automatically" if ingles else "Saltar solas"
    op_auto.description = ("On: cutscenes are skipped by themselves, no key needed." if ingles
                           else "Encendido: las cinemáticas se saltan solas, sin apretar la tecla.")
    op_auto.description_title = op_auto.display_name
    _tecla.display_name = "Skip cutscene" if ingles else "Saltar cinemática"
    _tecla.description = ("Skips the cutscene being played." if ingles
                          else "Salta la cinemática que se está viendo.")


def _aplicar_idioma(_op, valor):
    _textos(valor == "English")


op_idioma = SpinnerOption("Idioma / Language", "Español", ["Español", "English"], wrap_enabled=True,
                          description="Idioma del menú del mod / Mod menu language. "
                                      "Cierra y vuelve a abrir el menú / Close and reopen the menu.",
                          on_change_anytime=_aplicar_idioma)

try:
    if REGISTRO.exists() and REGISTRO.stat().st_size > 200_000:
        REGISTRO.write_text("", encoding="utf-8")
except Exception:
    pass
log("=== Saltar cinemáticas 1.0.0 cargado")
build_mod(options=[op_idioma, op_auto], keybinds=[_tecla])
_aplicar_idioma(op_idioma, op_idioma.value)
