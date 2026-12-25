"""Carga de las provincias turcas desde el índice y el paquete regional."""
import json
import zipfile

from juego import ciudades, i18n, rutas


def test_carga_indice_regional_y_datos_diferidos_desde_zip(tmp_path, monkeypatch):
    carpeta = tmp_path / "ciudades"
    (carpeta / "mapas").mkdir(parents=True)
    (carpeta / "vida").mkdir()

    monkeypatch.setattr(rutas, "DATOS", str(tmp_path))
    monkeypatch.setattr(i18n, "actual", lambda: "es")

    mapa_base = {"mapa": {"id": "ciudad_base", "nombre": "Ciudad base"}}
    vida_base = {"id": "ciudad_base", "gente_ciudad": [], "misiones": []}
    (carpeta / "mapas" / "ciudad_base.json").write_text(
        json.dumps(mapa_base, ensure_ascii=False), encoding="utf-8"
    )
    (carpeta / "vida" / "ciudad_base.json").write_text(
        json.dumps(vida_base, ensure_ascii=False), encoding="utf-8"
    )
    (carpeta / "indice.json").write_text(
        json.dumps({"ciudades": [{
            "id": "ciudad_base", "mapa": "mapas/ciudad_base.json",
            "vida": "vida/ciudad_base.json"
        }]}),
        encoding="utf-8",
    )

    mapa_regional = {"mapa": {"id": "turquia_prueba", "nombre": "Yelkovan"}}
    vida_regional = {
        "id": "turquia_prueba",
        "gente_ciudad": [{"id": "turquia_prueba_npc", "nombre": "Ayla"}],
        "misiones": [],
    }
    (carpeta / "indice_turquia.json").write_text(
        json.dumps({"ciudades": [{
            "id": "turquia_prueba", "mapa": "mapas/turquia_prueba.json",
            "vida": "vida/turquia_prueba.json"
        }]}),
        encoding="utf-8",
    )
    with zipfile.ZipFile(carpeta / "paquete_provincias_turcas.zip", "w") as z:
        z.writestr("mapas/turquia_prueba.json", json.dumps(mapa_regional, ensure_ascii=False))
        z.writestr("vida/turquia_prueba.json", json.dumps(vida_regional, ensure_ascii=False))

    mapas, errores = ciudades.cargar_mapas()
    assert errores == []
    assert {m["id"] for m in mapas} == {"ciudad_base", "turquia_prueba"}

    vida = ciudades.cargar_vida("turquia_prueba")
    assert vida is not None
    assert vida["gente_ciudad"][0]["id"] == "turquia_prueba_npc"
