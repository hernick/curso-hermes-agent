import pytest

from inventario import Producto, productos_bajo_minimo, reponer, total_pedido


def test_total_sin_descuento():
    teclado = Producto("TEC-01", "Teclado", 50.0, 10)
    assert total_pedido([(teclado, 2)]) == 121.0


def test_total_con_descuento_del_10_por_ciento():
    teclado = Producto("TEC-01", "Teclado", 50.0, 10)
    # base 100 € - 10 % = 90 € + 21 % IVA = 108,90 €
    assert total_pedido([(teclado, 2)], descuento=0.10) == 108.9


def test_reponer_rechaza_cantidades_no_positivas():
    raton = Producto("RAT-01", "Ratón", 20.0, 3)
    with pytest.raises(ValueError):
        reponer(raton, 0)


def test_total_rechaza_descuento_fuera_de_rango():
    teclado = Producto("TEC-01", "Teclado", 50.0, 10)
    with pytest.raises(ValueError):
        total_pedido([(teclado, 1)], descuento=-0.1)
    with pytest.raises(ValueError):
        total_pedido([(teclado, 1)], descuento=1.5)


def test_productos_bajo_minimo_es_estricto():
    productos = [
        Producto("BAJO-01", "Cable", 5.0, stock=4, stock_minimo=5),
        Producto("EXACTO-01", "Ratón", 20.0, stock=5, stock_minimo=5),
        Producto("OK-01", "Teclado", 50.0, stock=10, stock_minimo=5),
    ]
    assert productos_bajo_minimo(productos) == ["BAJO-01"]


def test_reponer_suma_stock():
    raton = Producto("RAT-01", "Ratón", 20.0, 3)
    reponer(raton, 4)
    assert raton.stock == 7
