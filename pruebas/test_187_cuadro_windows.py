"""Foro 1052 y 1058 (1.8.6): el cuadro de texto de Windows, para escribir en cualquier idioma y editar a gusto."""
import ctypes
import sys
import threading
import time

import pygame
import pytest

from juego import config, cuadro_windows as CW
from juego.menus import EntradaTexto


def test_la_opcion():
    assert config.POR_DEFECTO["cuadro_windows"] == "f2" and config.OPCIONES["cuadro_windows"] == ["f2", "siempre", "no"]


def _responder(titulo, texto, ok=True):
    """Lo que haría quien juega: encuentra el cuadro, escribe y pulsa Aceptar (o Cancelar)."""
    user32 = ctypes.WinDLL("user32")
    HWND = ctypes.c_void_p
    user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
    user32.FindWindowW.restype = HWND
    user32.GetDlgItem.argtypes = [HWND, ctypes.c_int]
    user32.GetDlgItem.restype = HWND
    user32.SetWindowTextW.argtypes = [HWND, ctypes.c_wchar_p]
    user32.SetWindowTextW.restype = ctypes.c_int
    user32.PostMessageW.argtypes = [HWND, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t]
    user32.PostMessageW.restype = ctypes.c_int
    for _ in range(100):
        h = user32.FindWindowW(None, titulo)
        if h:
            edit = user32.GetDlgItem(h, CW.ID_EDIT)
            if not edit or not user32.SetWindowTextW(edit, texto):
                return
            user32.PostMessageW(h, CW.WM_COMMAND, CW.IDOK if ok else CW.IDCANCEL, 0)
            return
        time.sleep(0.05)


@pytest.mark.skipif(sys.platform != "win32", reason="solo en Windows")
def test_el_cuadro_de_windows_devuelve_lo_escrito_en_cualquier_idioma():
    t = threading.Thread(target=_responder, args=("Prueba del cuadro", "你好, Dani. Привет, ¿qué tal?"))
    t.start()
    assert CW.pedir("Prueba del cuadro", "hola") == "你好, Dani. Привет, ¿qué tal?"
    t.join()
    t = threading.Thread(target=_responder, args=("Prueba del cuadro", "nada", False))
    t.start()
    assert CW.pedir("Prueba del cuadro") is None
    t.join()


def test_f2_en_el_cuadro_del_juego_usa_el_de_windows(robot, monkeypatch):
    hecho = []
    monkeypatch.setattr(CW, "disponible", lambda: True)
    monkeypatch.setattr(CW, "pedir", lambda titulo, inicial="", maximo=120, secreto=False, ventana=None: "xin chào")
    e = EntradaTexto(robot.app, "Tu mensaje", hecho.append)
    robot.app.abrir(e)
    robot.app.cfg["cuadro_windows"] = "f2"
    e.tecla(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F2, mod=0, unicode=""))
    assert e.aceptado and e.texto == "xin chào"
