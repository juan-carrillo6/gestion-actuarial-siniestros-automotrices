# -*- coding: utf-8 -*-
"""
Sistema de Gestión y Análisis Actuarial de Siniestros Automotrices
Autor: Juan Carrillo Salazar
Asignatura: Cálculo Actuarial I
Motor analítico: SQLite 3 + Pandas + Matplotlib
"""

from pathlib import Path
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt


def mostrar_tabla(titulo: str, df: pd.DataFrame) -> None:
    """Imprime un DataFrame con formato limpio en consola."""
    print(f"\n{'=' * 75}")
    print(titulo)
    print(f"{'=' * 75}")
    if df.empty:
        print("(Sin registros)")
    else:
        print(df.to_string(index=False))


def crear_esquema(cursor: sqlite3.Cursor) -> None:
    """Crea la estructura relacional normalizada hasta Tercera Forma Normal (3FN)."""
    cursor.execute("PRAGMA foreign_keys = ON;")
    sql_setup = """
    DROP TABLE IF EXISTS BITACORA_SINIESTROS_HISTORICO;
    DROP TABLE IF EXISTS PAGOS;
    DROP TABLE IF EXISTS EVALUACIONES;
    DROP TABLE IF EXISTS SINIESTROS;
    DROP TABLE IF EXISTS AJUSTADORES;
    DROP TABLE IF EXISTS TIPOS_SINIESTRO;
    DROP TABLE IF EXISTS POLIZA_COBERTURA;
    DROP TABLE IF EXISTS COBERTURAS;
    DROP TABLE IF EXISTS POLIZAS;
    DROP TABLE IF EXISTS VEHICULOS;
    DROP TABLE IF EXISTS TIPOS_SEGURO;
    DROP TABLE IF EXISTS CLIENTES;

    CREATE TABLE CLIENTES (
        cliente_id        INTEGER PRIMARY KEY AUTOINCREMENT,
        rfc               TEXT NOT NULL UNIQUE,
        nombre            TEXT NOT NULL,
        apellido_paterno  TEXT NOT NULL,
        apellido_materno  TEXT NULL,
        fecha_nacimiento  TEXT NOT NULL,
        genero            TEXT NOT NULL CHECK(genero IN ('M', 'F', 'O')),
        estado_residencia TEXT NOT NULL,
        ciudad            TEXT NOT NULL,
        codigo_postal     TEXT NOT NULL CHECK(length(codigo_postal) = 5),
        telefono          TEXT NOT NULL,
        email             TEXT NOT NULL UNIQUE,
        fecha_registro    TEXT NOT NULL,
        estado_cliente    TEXT NOT NULL DEFAULT 'ACTIVO' CHECK(estado_cliente IN ('ACTIVO', 'INACTIVO', 'SUSPENDIDO'))
    );

    CREATE TABLE TIPOS_SEGURO (
        tipo_seguro_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_producto    TEXT NOT NULL UNIQUE,
        nombre_producto    TEXT NOT NULL,
        descripcion        TEXT NULL,
        deducible_base_pct REAL NOT NULL DEFAULT 5.00 CHECK(deducible_base_pct >= 0 AND deducible_base_pct <= 50),
        prima_base_anual   REAL NOT NULL CHECK(prima_base_anual > 0),
        activo             INTEGER NOT NULL DEFAULT 1
    );

    CREATE TABLE VEHICULOS (
        vehiculo_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente_id      INTEGER NOT NULL,
        vin             TEXT NOT NULL UNIQUE,
        placas          TEXT NOT NULL UNIQUE,
        marca           TEXT NOT NULL,
        modelo          TEXT NOT NULL,
        anio            INTEGER NOT NULL CHECK(anio BETWEEN 1990 AND 2030),
        tipo_vehiculo   TEXT NOT NULL CHECK(tipo_vehiculo IN ('SEDAN', 'SUV', 'PICKUP', 'HATCHBACK', 'DEPORTIVO', 'UTILITARIO')),
        valor_comercial REAL NOT NULL CHECK(valor_comercial > 0),
        uso_vehiculo    TEXT NOT NULL DEFAULT 'PARTICULAR' CHECK(uso_vehiculo IN ('PARTICULAR', 'COMERCIAL', 'PLATAFORMA')),
        FOREIGN KEY (cliente_id) REFERENCES CLIENTES(cliente_id) ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE POLIZAS (
        poliza_id        INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_poliza    TEXT NOT NULL UNIQUE,
        cliente_id       INTEGER NOT NULL,
        vehiculo_id      INTEGER NOT NULL,
        tipo_seguro_id   INTEGER NOT NULL,
        fecha_inicio     TEXT NOT NULL,
        fecha_fin        TEXT NOT NULL CHECK(fecha_fin > fecha_inicio),
        prima_neta_anual REAL NOT NULL CHECK(prima_neta_anual > 0),
        suma_asegurada   REAL NOT NULL CHECK(suma_asegurada > 0),
        deducible_pct    REAL NOT NULL DEFAULT 5.00 CHECK(deducible_pct >= 0 AND deducible_pct <= 50),
        estado_poliza    TEXT NOT NULL DEFAULT 'VIGENTE' CHECK(estado_poliza IN ('VIGENTE', 'VENCIDA', 'CANCELADA', 'PENDIENTE')),
        FOREIGN KEY (cliente_id) REFERENCES CLIENTES(cliente_id) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (vehiculo_id) REFERENCES VEHICULOS(vehiculo_id) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (tipo_seguro_id) REFERENCES TIPOS_SEGURO(tipo_seguro_id) ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE COBERTURAS (
        cobertura_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_cobertura TEXT NOT NULL UNIQUE,
        nombre_cobertura TEXT NOT NULL,
        descripcion      TEXT NULL,
        limite_maximo    REAL NOT NULL CHECK(limite_maximo > 0),
        es_obligatoria   INTEGER NOT NULL DEFAULT 0
    );

    CREATE TABLE POLIZA_COBERTURA (
        poliza_id                INTEGER NOT NULL,
        cobertura_id             INTEGER NOT NULL,
        prima_cobertura          REAL NOT NULL CHECK(prima_cobertura >= 0),
        limite_contratado        REAL NOT NULL CHECK(limite_contratado > 0),
        deducible_especifico_pct REAL NOT NULL DEFAULT 0.00 CHECK(deducible_especifico_pct >= 0 AND deducible_especifico_pct <= 50),
        PRIMARY KEY (poliza_id, cobertura_id),
        FOREIGN KEY (poliza_id) REFERENCES POLIZAS(poliza_id) ON UPDATE CASCADE ON DELETE CASCADE,
        FOREIGN KEY (cobertura_id) REFERENCES COBERTURAS(cobertura_id) ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE TIPOS_SINIESTRO (
        tipo_siniestro_id      INTEGER PRIMARY KEY AUTOINCREMENT,
        codigo_siniestro       TEXT NOT NULL UNIQUE,
        nombre_tipo            TEXT NOT NULL,
        categoria_riesgo       TEXT NOT NULL CHECK(categoria_riesgo IN ('BAJO', 'MEDIO', 'ALTO', 'CATASTROFICO')),
        descripcion            TEXT NULL,
        cobertura_principal_id INTEGER NOT NULL,
        FOREIGN KEY (cobertura_principal_id) REFERENCES COBERTURAS(cobertura_id) ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE AJUSTADORES (
        ajustador_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        numero_empleado    TEXT NOT NULL UNIQUE,
        nombre_completo    TEXT NOT NULL,
        cedula_profesional TEXT NOT NULL UNIQUE,
        telefono           TEXT NOT NULL,
        email              TEXT NOT NULL UNIQUE,
        region_asignada    TEXT NOT NULL,
        fecha_ingreso      TEXT NOT NULL,
        estado_ajustador   TEXT NOT NULL DEFAULT 'ACTIVO' CHECK(estado_ajustador IN ('ACTIVO', 'INACTIVO', 'VACACIONES'))
    );

    CREATE TABLE SINIESTROS (
        siniestro_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        folio_siniestro    TEXT NOT NULL UNIQUE,
        poliza_id          INTEGER NOT NULL,
        vehiculo_id        INTEGER NOT NULL,
        tipo_siniestro_id  INTEGER NOT NULL,
        fecha_ocurrencia   TEXT NOT NULL,
        fecha_reporte      TEXT NOT NULL CHECK(fecha_reporte >= fecha_ocurrencia),
        ubicacion_estado   TEXT NOT NULL,
        ubicacion_ciudad   TEXT NOT NULL,
        descripcion_hechos TEXT NOT NULL,
        monto_reclamado    REAL NOT NULL CHECK(monto_reclamado >= 0),
        estado_siniestro   TEXT NOT NULL DEFAULT 'REPORTADO' CHECK(estado_siniestro IN ('REPORTADO', 'EN_EVALUACION', 'APROBADO', 'RECHAZADO', 'PAGADO_PARCIAL', 'CERRADO_PAGADO')),
        FOREIGN KEY (poliza_id) REFERENCES POLIZAS(poliza_id) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (vehiculo_id) REFERENCES VEHICULOS(vehiculo_id) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (tipo_siniestro_id) REFERENCES TIPOS_SINIESTRO(tipo_siniestro_id) ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE EVALUACIONES (
        evaluacion_id       INTEGER PRIMARY KEY AUTOINCREMENT,
        siniestro_id        INTEGER NOT NULL,
        ajustador_id        INTEGER NOT NULL,
        fecha_evaluacion    TEXT NOT NULL,
        responsabilidad     TEXT NOT NULL CHECK(responsabilidad IN ('ASEGURADO', 'TERCERO', 'COMPARTIDA', 'SIN_RESPONSABILIDAD')),
        porcentaje_culpa    REAL NOT NULL DEFAULT 0.00 CHECK(porcentaje_culpa >= 0 AND porcentaje_culpa <= 100),
        monto_valuado_danos REAL NOT NULL CHECK(monto_valuado_danos >= 0),
        deducible_aplicado  REAL NOT NULL DEFAULT 0.00 CHECK(deducible_aplicado >= 0),
        monto_aprobado      REAL NOT NULL CHECK(monto_aprobado >= 0),
        dictamen            TEXT NOT NULL CHECK(dictamen IN ('PROCEDENTE', 'IMPROCEDENTE', 'PENDIENTE_DOCUMENTOS')),
        observaciones       TEXT NULL,
        FOREIGN KEY (siniestro_id) REFERENCES SINIESTROS(siniestro_id) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (ajustador_id) REFERENCES AJUSTADORES(ajustador_id) ON UPDATE CASCADE ON DELETE RESTRICT
    );

    CREATE TABLE PAGOS (
        pago_id         INTEGER PRIMARY KEY AUTOINCREMENT,
        referencia_pago TEXT NOT NULL UNIQUE,
        siniestro_id    INTEGER NOT NULL,
        evaluacion_id   INTEGER NOT NULL,
        fecha_pago      TEXT NOT NULL,
        monto_pagado    REAL NOT NULL CHECK(monto_pagado > 0),
        metodo_pago     TEXT NOT NULL CHECK(metodo_pago IN ('TRANSFERENCIA', 'CHEQUE', 'PAGO_DIRECTO_TALLER')),
        tipo_pago       TEXT NOT NULL CHECK(tipo_pago IN ('INDEMNIZACION_TOTAL', 'ANTICIPO', 'FINIQUITO', 'REEMBOLSO_GRUA')),
        estado_pago     TEXT NOT NULL DEFAULT 'LIQUIDADO' CHECK(estado_pago IN ('PROGRAMADO', 'LIQUIDADO', 'CANCELADO')),
        FOREIGN KEY (siniestro_id) REFERENCES SINIESTROS(siniestro_id) ON UPDATE CASCADE ON DELETE RESTRICT,
        FOREIGN KEY (evaluacion_id) REFERENCES EVALUACIONES(evaluacion_id) ON UPDATE CASCADE ON DELETE RESTRICT
    );
    """
    for stmt in sql_setup.split(";"):
        if stmt.strip():
            cursor.execute(stmt)


def poblar_datos(cursor: sqlite3.Cursor, conn: sqlite3.Connection) -> None:
    """Inserta los datos sintéticos coherentes de suscripción, siniestros y pagos."""
    clientes_data = [
        ('MAGA850312HT1', 'Alejandro', 'Martínez', 'García', '1985-03-12', 'M', 'Michoacán', 'Morelia', '58000', '4431122334', 'alejandro.martinez@correo.mx', '2023-01-15', 'ACTIVO'),
        ('LOPE900724MJ2', 'Sofía', 'López', 'Pérez', '1990-07-24', 'F', 'CDMX', 'Benito Juárez', '03100', '5523456789', 'sofia.lopez@correo.mx', '2023-02-10', 'ACTIVO'),
        ('HECR781105HN3', 'Carlos', 'Hernández', 'Cruz', '1978-11-05', 'M', 'Jalisco', 'Guadalajara', '44100', '3312345678', 'carlos.hernandez@correo.mx', '2023-03-05', 'ACTIVO'),
        ('GORM920118ML4', 'Mariana', 'Gómez', 'Ruiz', '1992-01-18', 'F', 'Nuevo León', 'Monterrey', '64000', '8123456789', 'mariana.gomez@correo.mx', '2023-04-20', 'ACTIVO'),
        ('SAJD880630HG5', 'Diego', 'Sánchez', 'Jiménez', '1988-06-30', 'M', 'Michoacán', 'Uruapan', '60000', '4521112233', 'diego.sanchez@correo.mx', '2023-05-12', 'ACTIVO'),
        ('TORV950914MC6', 'Valeria', 'Torres', 'Vargas', '1995-09-14', 'F', 'Querétaro', 'Querétaro', '76000', '4422223344', 'valeria.torres@correo.mx', '2023-06-18', 'ACTIVO'),
        ('RAME810422HJ7', 'Eduardo', 'Ramírez', 'Mendoza', '1981-04-22', 'M', 'Guanajuato', 'León', '37000', '4773334455', 'eduardo.ramirez@correo.mx', '2023-07-01', 'ACTIVO'),
        ('FLOC871209MN8', 'Camila', 'Flores', 'Ortiz', '1987-12-09', 'F', 'CDMX', 'Coyoacán', '04000', '5534567890', 'camila.flores@correo.mx', '2023-08-14', 'ACTIVO'),
        ('VAZR750803HP9', 'Roberto', 'Vázquez', 'Reyes', '1975-08-03', 'M', 'Puebla', 'Puebla', '72000', '2224445566', 'roberto.vazquez@correo.mx', '2023-09-25', 'ACTIVO'),
        ('CASL930519MD0', 'Lucía', 'Castillo', 'Díaz', '1993-05-19', 'F', 'Jalisco', 'Zapopan', '45010', '3345678901', 'lucia.castillo@correo.mx', '2023-10-10', 'ACTIVO'),
        ('MORA840211HG1', 'Fernando', 'Morales', 'Aguilar', '1984-02-11', 'M', 'Michoacán', 'Morelia', '58260', '4435556677', 'fernando.morales@correo.mx', '2023-11-03', 'ACTIVO'),
        ('REVP961027MJ2', 'Paola', 'Reyes', 'Vega', '1996-10-27', 'F', 'Estado de México', 'Naucalpan', '53000', '5545678901', 'paola.reyes@correo.mx', '2024-01-08', 'ACTIVO'),
        ('GUZM790715HC3', 'Javier', 'Guzmán', 'Castro', '1979-07-15', 'M', 'Nuevo León', 'San Pedro', '66220', '8156789012', 'javier.guzman@correo.mx', '2024-02-14', 'ACTIVO'),
        ('NAVA910308MS4', 'Andrea', 'Navarro', 'Silva', '1991-03-08', 'F', 'Querétaro', 'El Marqués', '76240', '4426667788', 'andrea.navarro@correo.mx', '2024-03-22', 'ACTIVO'),
        ('DELR861129HR5', 'Ricardo', 'Delgado', 'Ríos', '1986-11-29', 'M', 'Guanajuato', 'Irapuato', '36500', '4627778899', 'ricardo.delgado@correo.mx', '2024-04-17', 'ACTIVO'),
        ('MEJI940404MC6', 'Fernanda', 'Mejía', 'Contreras', '1994-04-04', 'F', 'CDMX', 'Miguel Hidalgo', '11560', '5556789012', 'fernanda.mejia@correo.mx', '2024-05-09', 'ACTIVO'),
        ('OROZ820916HJ7', 'Héctor', 'Orozco', 'Juárez', '1982-09-16', 'M', 'Michoacán', 'Zamora', '59600', '3518889900', 'hector.orozco@correo.mx', '2024-06-21', 'ACTIVO'),
        ('PENA890125MN8', 'Natalia', 'Peña', 'Núñez', '1989-01-25', 'F', 'Jalisco', 'Guadalajara', '44600', '3367890123', 'natalia.pena@correo.mx', '2024-07-11', 'ACTIVO'),
        ('CRUZ770610HP9', 'Sergio', 'Cruz', 'Paredes', '1977-06-10', 'M', 'Puebla', 'Cholula', '72760', '2229990011', 'sergio.cruz@correo.mx', '2024-08-05', 'INACTIVO'),
        ('SALG971201MR0', 'Renata', 'Salgado', 'Rojas', '1997-12-01', 'F', 'CDMX', 'Cuauhtémoc', '06700', '5567890123', 'renata.salgado@correo.mx', '2024-09-19', 'ACTIVO')
    ]
    cursor.executemany(
        "INSERT INTO CLIENTES (rfc, nombre, apellido_paterno, apellido_materno, fecha_nacimiento, genero, estado_residencia, ciudad, codigo_postal, telefono, email, fecha_registro, estado_cliente) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        clientes_data
    )

    tipos_seguro_data = [
        ('AMP-01', 'Cobertura Amplia Plus', 'Protección integral ante daños materiales, robo total, RC y gastos médicos', 5.00, 14500.00, 1),
        ('AMP-02', 'Cobertura Amplia Estándar', 'Protección por colisión, robo total y responsabilidad civil', 5.00, 11200.00, 1),
        ('LIM-03', 'Cobertura Limitada', 'Robo total del vehículo y responsabilidad civil a terceros', 10.00, 7400.00, 1),
        ('RC-04', 'Responsabilidad Civil Básica', 'Cobertura obligatoria por daños a terceros en bienes y personas', 0.00, 4200.00, 1)
    ]
    cursor.executemany(
        "INSERT INTO TIPOS_SEGURO (codigo_producto, nombre_producto, descripcion, deducible_base_pct, prima_base_anual, activo) VALUES (?,?,?,?,?,?)",
        tipos_seguro_data
    )

    vehiculos_data = [
        (1, '3N1CN7AD5KL100001', 'PFA101A', 'Nissan', 'Versa', 2022, 'SEDAN', 285000.00, 'PARTICULAR'),
        (1, '1HGCV1F34LA100002', 'PFA102B', 'Honda', 'Accord', 2023, 'SEDAN', 520000.00, 'PARTICULAR'),
        (2, '3VW2B7AJ9KM100003', 'CDX201A', 'Volkswagen', 'Jetta', 2021, 'SEDAN', 340000.00, 'PARTICULAR'),
        (3, '2T3F1RFV8MW100004', 'JLS301A', 'Toyota', 'RAV4', 2023, 'SUV', 610000.00, 'PARTICULAR'),
        (3, '1FTFW1E50NF100005', 'JLS302B', 'Ford', 'F-150', 2022, 'PICKUP', 780000.00, 'COMERCIAL'),
        (4, 'KM8J3CA46MU100006', 'NLE401A', 'Hyundai', 'Tucson', 2022, 'SUV', 495000.00, 'PARTICULAR'),
        (5, '3MZBPABL2NM100007', 'PFA501A', 'Mazda', 'Mazda3', 2023, 'HATCHBACK', 410000.00, 'PARTICULAR'),
        (6, '1C4RJFBG5LC100008', 'QRO601A', 'Jeep', 'Grand Cherokee', 2021, 'SUV', 740000.00, 'PARTICULAR'),
        (7, '3GNAXKEV5NL100009', 'GTO701A', 'Chevrolet', 'Equinox', 2022, 'SUV', 460000.00, 'PARTICULAR'),
        (8, 'WAUANAF49KN100010', 'CDX801A', 'Audi', 'A4', 2021, 'DEPORTIVO', 680000.00, 'PARTICULAR'),
        (9, '3N1AB8CV4MY100011', 'PUE901A', 'Nissan', 'Sentra', 2022, 'SEDAN', 365000.00, 'PLATAFORMA'),
        (10, '5NPE24AF8KH100012', 'JLS010A', 'Kia', 'Forte', 2023, 'SEDAN', 355000.00, 'PARTICULAR'),
        (11, '3FA6P0HD4LR100013', 'PFA011A', 'Nissan', 'NP300', 2021, 'PICKUP', 430000.00, 'COMERCIAL'),
        (12, '1N4BL4BV5MC100014', 'MEX012A', 'Chevrolet', 'Aveo', 2022, 'SEDAN', 245000.00, 'PLATAFORMA'),
        (13, 'WBA5R1C52KA100015', 'NLE013A', 'BMW', 'Serie 3', 2022, 'DEPORTIVO', 820000.00, 'PARTICULAR'),
        (14, 'JM3KFBCM8N0100016', 'QRO014A', 'Mazda', 'CX-5', 2023, 'SUV', 560000.00, 'PARTICULAR'),
        (15, '3GCUYDED7MG100017', 'GTO015A', 'Chevrolet', 'Silverado', 2021, 'PICKUP', 710000.00, 'COMERCIAL'),
        (16, '3KPF24AD9NE100018', 'CDX016A', 'Kia', 'Rio', 2023, 'HATCHBACK', 290000.00, 'PARTICULAR'),
        (17, '1G1ZD5ST4LF100019', 'PFA017A', 'Toyota', 'Hilux', 2022, 'PICKUP', 540000.00, 'COMERCIAL'),
        (18, '3VV3B7AX4MM100020', 'JLS018A', 'Volkswagen', 'Tiguan', 2023, 'SUV', 590000.00, 'PARTICULAR'),
        (19, '3N1CN8AE1ML100021', 'PUE019A', 'Nissan', 'March', 2020, 'HATCHBACK', 210000.00, 'PARTICULAR'),
        (20, '2HGFG3B50KH100022', 'CDX020A', 'Honda', 'Civic', 2022, 'SEDAN', 435000.00, 'PARTICULAR')
    ]
    cursor.executemany(
        "INSERT INTO VEHICULOS (cliente_id, vin, placas, marca, modelo, anio, tipo_vehiculo, valor_comercial, uso_vehiculo) VALUES (?,?,?,?,?,?,?,?,?)",
        vehiculos_data
    )

    polizas_data = [
        ('POL-2024-0001', 1, 1, 2, '2024-01-15', '2025-01-15', 11200.00, 285000.00, 5.00, 'VENCIDA'),
        ('POL-2025-0002', 1, 1, 1, '2025-01-15', '2026-01-15', 14200.00, 270000.00, 5.00, 'VENCIDA'),
        ('POL-2026-0003', 1, 2, 1, '2026-01-20', '2027-01-20', 16500.00, 520000.00, 5.00, 'VIGENTE'),
        ('POL-2025-0004', 2, 3, 2, '2025-03-01', '2026-03-01', 11500.00, 340000.00, 5.00, 'VENCIDA'),
        ('POL-2026-0005', 2, 3, 1, '2026-03-01', '2027-03-01', 14800.00, 325000.00, 5.00, 'VIGENTE'),
        ('POL-2025-0006', 3, 4, 1, '2025-04-10', '2026-04-10', 17200.00, 610000.00, 5.00, 'VENCIDA'),
        ('POL-2026-0007', 3, 5, 1, '2026-02-01', '2027-02-01', 21500.00, 780000.00, 5.00, 'VIGENTE'),
        ('POL-2025-0008', 4, 6, 2, '2025-05-15', '2026-05-15', 12400.00, 495000.00, 5.00, 'VENCIDA'),
        ('POL-2026-0009', 4, 6, 1, '2026-05-15', '2027-05-15', 15300.00, 480000.00, 5.00, 'VIGENTE'),
        ('POL-2025-0010', 5, 7, 2, '2025-06-01', '2026-06-01', 11800.00, 410000.00, 5.00, 'VENCIDA'),
        ('POL-2026-0011', 5, 7, 1, '2026-06-01', '2027-06-01', 14900.00, 395000.00, 5.00, 'VIGENTE'),
        ('POL-2025-0012', 6, 8, 1, '2025-07-10', '2026-07-10', 18900.00, 740000.00, 5.00, 'VENCIDA'),
        ('POL-2026-0013', 7, 9, 2, '2026-01-10', '2027-01-10', 12100.00, 460000.00, 5.00, 'VIGENTE'),
        ('POL-2025-0014', 8, 10, 1, '2025-08-01', '2026-08-01', 19400.00, 680000.00, 5.00, 'VENCIDA'),
        ('POL-2026-0015', 9, 11, 3, '2026-01-05', '2027-01-05', 8900.00, 365000.00, 10.00, 'VIGENTE'),
        ('POL-2026-0016', 10, 12, 2, '2026-02-14', '2027-02-14', 11400.00, 355000.00, 5.00, 'VIGENTE'),
        ('POL-2025-0017', 11, 13, 3, '2025-09-01', '2026-09-01', 8600.00, 430000.00, 10.00, 'VENCIDA'),
        ('POL-2026-0018', 12, 14, 4, '2026-03-15', '2027-03-15', 4500.00, 245000.00, 0.00, 'VIGENTE'),
        ('POL-2026-0019', 13, 15, 1, '2026-04-01', '2027-04-01', 22800.00, 820000.00, 5.00, 'VIGENTE'),
        ('POL-2026-0020', 14, 16, 2, '2026-04-20', '2027-04-20', 12900.00, 560000.00, 5.00, 'VIGENTE'),
        ('POL-2026-0021', 15, 17, 1, '2026-05-01', '2027-05-01', 18400.00, 710000.00, 5.00, 'VIGENTE'),
        ('POL-2026-0022', 16, 18, 3, '2026-05-10', '2027-05-10', 7600.00, 290000.00, 10.00, 'VIGENTE'),
        ('POL-2026-0023', 17, 19, 2, '2026-06-05', '2027-06-05', 13600.00, 540000.00, 5.00, 'VIGENTE'),
        ('POL-2026-0024', 18, 20, 1, '2026-06-20', '2027-06-20', 16800.00, 590000.00, 5.00, 'VIGENTE'),
        ('POL-2024-0025', 19, 21, 4, '2024-08-10', '2025-08-10', 4200.00, 210000.00, 0.00, 'CANCELADA')
    ]
    cursor.executemany(
        "INSERT INTO POLIZAS (numero_poliza, cliente_id, vehiculo_id, tipo_seguro_id, fecha_inicio, fecha_fin, prima_neta_anual, suma_asegurada, deducible_pct, estado_poliza) VALUES (?,?,?,?,?,?,?,?,?,?)",
        polizas_data
    )

    coberturas_data = [
        ('DM', 'Daños Materiales', 'Reparación o pérdida total por colisión, vuelco o fenómenos naturales', 850000.00, 0),
        ('RT', 'Robo Total', 'Indemnización por robo o asalto de la unidad asegurada', 850000.00, 0),
        ('RC', 'Responsabilidad Civil', 'Daños causados a terceros en sus bienes o personas', 3000000.00, 1),
        ('GM', 'Gastos Médicos Ocupantes', 'Atención médica para conductor y pasajeros tras accidente', 500000.00, 0),
        ('AL', 'Asistencia Legal y Vial', 'Defensa jurídica, grúa y auxilio vial 24/7', 150000.00, 0),
        ('CR', 'Rotura de Cristales', 'Reposición de parabrisas y cristales laterales', 45000.00, 0)
    ]
    cursor.executemany(
        "INSERT INTO COBERTURAS (codigo_cobertura, nombre_cobertura, descripcion, limite_maximo, es_obligatoria) VALUES (?,?,?,?,?)",
        coberturas_data
    )

    cursor.execute("""
    INSERT INTO POLIZA_COBERTURA (poliza_id, cobertura_id, prima_cobertura, limite_contratado, deducible_especifico_pct)
    SELECT p.poliza_id, c.cobertura_id,
           CASE c.cobertura_id WHEN 1 THEN 5200.00 WHEN 2 THEN 3400.00 WHEN 3 THEN 2800.00 WHEN 4 THEN 1500.00 WHEN 5 THEN 900.00 ELSE 700.00 END,
           CASE WHEN c.cobertura_id IN (1,2) THEN p.suma_asegurada ELSE c.limite_maximo END,
           CASE c.cobertura_id WHEN 1 THEN p.deducible_pct WHEN 2 THEN 10.00 WHEN 6 THEN 20.00 ELSE 0.00 END
    FROM POLIZAS p CROSS JOIN COBERTURAS c WHERE p.tipo_seguro_id = 1;
    """)

    cursor.execute("""
    INSERT INTO POLIZA_COBERTURA (poliza_id, cobertura_id, prima_cobertura, limite_contratado, deducible_especifico_pct)
    SELECT p.poliza_id, c.cobertura_id,
           CASE c.cobertura_id WHEN 1 THEN 4500.00 WHEN 2 THEN 3000.00 WHEN 3 THEN 2500.00 ELSE 1200.00 END,
           CASE WHEN c.cobertura_id IN (1,2) THEN p.suma_asegurada WHEN c.cobertura_id = 3 THEN 2000000.00 ELSE 300000.00 END,
           CASE c.cobertura_id WHEN 1 THEN p.deducible_pct WHEN 2 THEN 10.00 ELSE 0.00 END
    FROM POLIZAS p CROSS JOIN COBERTURAS c WHERE p.tipo_seguro_id = 2 AND c.cobertura_id IN (1,2,3,4);
    """)

    cursor.execute("""
    INSERT INTO POLIZA_COBERTURA (poliza_id, cobertura_id, prima_cobertura, limite_contratado, deducible_especifico_pct)
    SELECT p.poliza_id, c.cobertura_id,
           CASE c.cobertura_id WHEN 2 THEN 3600.00 WHEN 3 THEN 2800.00 ELSE 1000.00 END,
           CASE WHEN c.cobertura_id = 2 THEN p.suma_asegurada WHEN c.cobertura_id = 3 THEN 1500000.00 ELSE 100000.00 END,
           CASE c.cobertura_id WHEN 2 THEN 10.00 ELSE 0.00 END
    FROM POLIZAS p CROSS JOIN COBERTURAS c WHERE p.tipo_seguro_id = 3 AND c.cobertura_id IN (2,3,5);
    """)

    cursor.execute("""
    INSERT INTO POLIZA_COBERTURA (poliza_id, cobertura_id, prima_cobertura, limite_contratado, deducible_especifico_pct)
    SELECT p.poliza_id, 3, 4200.00, 1500000.00, 0.00 FROM POLIZAS p WHERE p.tipo_seguro_id = 4;
    """)

    tipos_siniestro_data = [
        ('COL-ALC', 'Colisión por Alcance', 'MEDIO', 'Impacto frontal o trasero con otro vehículo en circulación', 1),
        ('ROB-TOT', 'Robo Total de Unidad', 'CATASTROFICO', 'Sustracción ilícita completa del vehículo asegurado', 2),
        ('DAN-TER', 'Daños a Terceros (RC)', 'ALTO', 'Afectación material o física a bienes o personas ajenas', 3),
        ('FEN-NAT', 'Fenómeno Natural / Granizo', 'ALTO', 'Daños por inundación, granizo o caída de árboles', 1),
        ('ROB-PAR', 'Cristales y Robo Parcial', 'BAJO', 'Rotura de cristales o sustracción de autopartes menores', 6),
        ('VOL-CAR', 'Volcadura en Carretera', 'CATASTROFICO', 'Pérdida de control con volcadura de la unidad', 1)
    ]
    cursor.executemany(
        "INSERT INTO TIPOS_SINIESTRO (codigo_siniestro, nombre_tipo, categoria_riesgo, descripcion, cobertura_principal_id) VALUES (?,?,?,?,?)",
        tipos_siniestro_data
    )

    ajustadores_data = [
        ('AJ-101', 'Ing. Mauricio Torres Saldaña', 'CED-AJ-8821', '4439001122', 'm.torres@aseguradora.mx', 'Occidente', '2020-03-10', 'ACTIVO'),
        ('AJ-102', 'Lic. Gabriela Méndez Ríos', 'CED-AJ-9045', '5590012233', 'g.mendez@aseguradora.mx', 'Centro', '2019-07-15', 'ACTIVO'),
        ('AJ-103', 'Ing. Rodrigo Aguilar Soto', 'CED-AJ-7732', '8190023344', 'r.aguilar@aseguradora.mx', 'Norte', '2021-11-01', 'ACTIVO'),
        ('AJ-104', 'Lic. Daniela Vázquez Mora', 'CED-AJ-6619', '3390034455', 'd.vazquez@aseguradora.mx', 'Bajío', '2022-05-20', 'ACTIVO'),
        ('AJ-105', 'Ing. Andrés Castillo León', 'CED-AJ-5504', '2229045566', 'a.castillo@aseguradora.mx', 'Sur-Golfo', '2023-02-12', 'VACACIONES')
    ]
    cursor.executemany(
        "INSERT INTO AJUSTADORES (numero_empleado, nombre_completo, cedula_profesional, telefono, email, region_asignada, fecha_ingreso, estado_ajustador) VALUES (?,?,?,?,?,?,?,?)",
        ajustadores_data
    )

    siniestros_data = [
        ('SIN-2024-001', 1, 1, 1, '2024-04-12 08:30:00', '2024-04-12 09:15:00', 'Michoacán', 'Morelia', 'Alcance en Av. Madero Poniente con daño en fascia trasera', 28500.00, 'CERRADO_PAGADO'),
        ('SIN-2024-002', 1, 1, 5, '2024-09-20 17:40:00', '2024-09-20 18:10:00', 'Michoacán', 'Morelia', 'Estrellamiento de parabrisas por piedra en libramiento', 9200.00, 'CERRADO_PAGADO'),
        ('SIN-2025-003', 2, 1, 1, '2025-03-05 14:20:00', '2025-03-05 14:45:00', 'Michoacán', 'Morelia', 'Colisión lateral leve en cruce semaforizado', 34000.00, 'CERRADO_PAGADO'),
        ('SIN-2025-004', 4, 3, 1, '2025-04-18 19:10:00', '2025-04-18 19:50:00', 'CDMX', 'Benito Juárez', 'Alcance en Viaducto Miguel Alemán', 45000.00, 'CERRADO_PAGADO'),
        ('SIN-2025-005', 6, 4, 4, '2025-06-22 16:00:00', '2025-06-22 17:30:00', 'Jalisco', 'Guadalajara', 'Granizada severa con abolladuras en cofre y toldo', 68000.00, 'CERRADO_PAGADO'),
        ('SIN-2025-006', 8, 6, 3, '2025-07-11 11:25:00', '2025-07-11 11:40:00', 'Nuevo León', 'Monterrey', 'Golpe a vehículo tercero al salir de estacionamiento', 31000.00, 'CERRADO_PAGADO'),
        ('SIN-2025-007', 10, 7, 5, '2025-08-03 21:00:00', '2025-08-04 08:00:00', 'Michoacán', 'Uruapan', 'Robo de espejo lateral y cristal de puerta derecha', 14500.00, 'RECHAZADO'),
        ('SIN-2025-008', 12, 8, 6, '2025-09-14 06:45:00', '2025-09-14 07:30:00', 'Querétaro', 'Querétaro', 'Salida de camino y volcadura en autopista México-Querétaro', 420000.00, 'CERRADO_PAGADO'),
        ('SIN-2025-009', 14, 10, 1, '2025-10-29 13:15:00', '2025-10-29 13:45:00', 'CDMX', 'Coyoacán', 'Colisión frontal en glorieta de Insurgentes', 115000.00, 'CERRADO_PAGADO'),
        ('SIN-2025-010', 17, 13, 2, '2025-11-19 23:00:00', '2025-11-20 06:30:00', 'Michoacán', 'Morelia', 'Robo total de camioneta estacionada en vía pública', 395000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-011', 3, 2, 1, '2026-02-08 09:10:00', '2026-02-08 09:35:00', 'Michoacán', 'Morelia', 'Impacto trasero por alcance en zona centro', 52000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-012', 5, 3, 4, '2026-03-12 18:20:00', '2026-03-12 19:00:00', 'CDMX', 'Benito Juárez', 'Daño por inundación parcial en paso a desnivel', 89000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-013', 7, 5, 3, '2026-03-25 10:05:00', '2026-03-25 10:30:00', 'Jalisco', 'Guadalajara', 'Daños a barda perimetral y poste municipal', 95000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-014', 7, 5, 1, '2026-05-14 15:40:00', '2026-05-14 16:00:00', 'Jalisco', 'Guadalajara', 'Colisión con transporte de carga en periférico', 142000.00, 'PAGADO_PARCIAL'),
        ('SIN-2026-015', 9, 6, 5, '2026-06-02 12:00:00', '2026-06-02 12:30:00', 'Nuevo León', 'Monterrey', 'Rotura de parabrisas en carretera nacional', 16800.00, 'CERRADO_PAGADO'),
        ('SIN-2026-016', 11, 7, 1, '2026-06-18 20:15:00', '2026-06-18 20:45:00', 'Michoacán', 'Uruapan', 'Colisión en intersección por omisión de alto', 64000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-017', 13, 9, 2, '2026-07-04 03:30:00', '2026-07-04 07:15:00', 'Guanajuato', 'León', 'Robo total con violencia en zona comercial', 440000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-018', 15, 11, 3, '2026-07-22 14:50:00', '2026-07-22 15:10:00', 'Puebla', 'Puebla', 'Daño a tercero por cambio de carril en servicio de plataforma', 48000.00, 'RECHAZADO'),
        ('SIN-2026-019', 16, 12, 1, '2026-08-09 17:05:00', '2026-08-09 17:30:00', 'Jalisco', 'Zapopan', 'Alcance múltiple en avenida López Mateos', 73000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-020', 18, 14, 3, '2026-08-27 09:40:00', '2026-08-27 10:00:00', 'Estado de México', 'Naucalpan', 'Daños materiales a motocicleta tercera', 39000.00, 'CERRADO_PAGADO'),
        ('SIN-2026-021', 19, 15, 6, '2026-09-11 22:15:00', '2026-09-11 23:00:00', 'Nuevo León', 'Monterrey', 'Volcadura por pavimento mojado en curva', 310000.00, 'APROBADO'),
        ('SIN-2026-022', 20, 16, 4, '2026-09-28 16:30:00', '2026-09-28 17:00:00', 'Querétaro', 'El Marqués', 'Caída de rama sobre cofre y parabrisas durante tormenta', 54000.00, 'EN_EVALUACION'),
        ('SIN-2026-023', 21, 17, 1, '2026-10-10 11:20:00', '2026-10-10 11:45:00', 'Guanajuato', 'Irapuato', 'Choque lateral con vehículo utilitario', 87000.00, 'APROBADO'),
        ('SIN-2026-024', 22, 18, 1, '2026-10-25 13:00:00', '2026-10-25 13:20:00', 'CDMX', 'Miguel Hidalgo', 'Daño en puerta lateral en póliza limitada sin cobertura DM', 29000.00, 'RECHAZADO'),
        ('SIN-2026-025', 23, 19, 3, '2026-11-08 18:10:00', '2026-11-08 18:40:00', 'Michoacán', 'Zamora', 'Impacto a vehículo estacionado en maniobra de reversa', 26000.00, 'EN_EVALUACION'),
        ('SIN-2026-026', 24, 20, 4, '2026-11-21 15:30:00', '2026-11-21 16:00:00', 'Jalisco', 'Guadalajara', 'Daño por granizo atípico en zona metropolitana', 61000.00, 'REPORTADO')
    ]
    cursor.executemany(
        "INSERT INTO SINIESTROS (folio_siniestro, poliza_id, vehiculo_id, tipo_siniestro_id, fecha_ocurrencia, fecha_reporte, ubicacion_estado, ubicacion_ciudad, descripcion_hechos, monto_reclamado, estado_siniestro) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        siniestros_data
    )

    evaluaciones_data = [
        (1, 1, '2024-04-13 11:00:00', 'TERCERO', 0.00, 27000.00, 0.00, 27000.00, 'PROCEDENTE', 'Responsabilidad acreditada al tercero; sin deducible'),
        (2, 1, '2024-09-21 10:30:00', 'SIN_RESPONSABILIDAD', 0.00, 9200.00, 1840.00, 7360.00, 'PROCEDENTE', 'Aplicado 20% deducible en cristales'),
        (3, 1, '2025-03-06 16:00:00', 'COMPARTIDA', 50.00, 32000.00, 13500.00, 18500.00, 'PROCEDENTE', 'Deducible 5% sobre suma asegurada'),
        (4, 2, '2025-04-19 12:00:00', 'ASEGURADO', 100.00, 44000.00, 17000.00, 27000.00, 'PROCEDENTE', 'Reparación autorizada en taller certificado'),
        (5, 4, '2025-06-23 15:00:00', 'SIN_RESPONSABILIDAD', 0.00, 65000.00, 30500.00, 34500.00, 'PROCEDENTE', 'Daños por granizo cubiertos bajo DM'),
        (6, 3, '2025-07-12 09:45:00', 'ASEGURADO', 100.00, 30500.00, 0.00, 30500.00, 'PROCEDENTE', 'Cobertura RC sin deducible'),
        (7, 1, '2025-08-04 14:00:00', 'SIN_RESPONSABILIDAD', 0.00, 14500.00, 0.00, 0.00, 'IMPROCEDENTE', 'Póliza Amplia Estándar sin cobertura de robo parcial de espejos'),
        (8, 4, '2025-09-15 11:30:00', 'ASEGURADO', 100.00, 415000.00, 37000.00, 378000.00, 'PROCEDENTE', 'Pérdida total declarada tras volcadura'),
        (9, 2, '2025-10-30 13:00:00', 'ASEGURADO', 100.00, 110000.00, 34000.00, 76000.00, 'PROCEDENTE', 'Colisión frontal procedente'),
        (10, 1, '2025-11-22 10:00:00', 'SIN_RESPONSABILIDAD', 0.00, 395000.00, 43000.00, 352000.00, 'PROCEDENTE', 'Carpeta de investigación validada por robo total'),
        (11, 1, '2026-02-09 12:15:00', 'TERCERO', 0.00, 50000.00, 0.00, 50000.00, 'PROCEDENTE', 'Tercero responsable; recuperación vía convenio'),
        (12, 2, '2026-03-13 17:00:00', 'SIN_RESPONSABILIDAD', 0.00, 86000.00, 16250.00, 69750.00, 'PROCEDENTE', 'Desbielamiento parcial por agua cubierto'),
        (13, 4, '2026-03-26 11:00:00', 'ASEGURADO', 100.00, 92000.00, 0.00, 92000.00, 'PROCEDENTE', 'Pago directo de RC bienes públicos'),
        (14, 4, '2026-05-15 16:30:00', 'COMPARTIDA', 50.00, 138000.00, 39000.00, 99000.00, 'PROCEDENTE', 'Autorizado anticipo mientras concluye hojalatería'),
        (15, 3, '2026-06-03 10:20:00', 'SIN_RESPONSABILIDAD', 0.00, 16500.00, 3300.00, 13200.00, 'PROCEDENTE', 'Reposición de parabrisas original'),
        (16, 1, '2026-06-19 15:40:00', 'ASEGURADO', 100.00, 62000.00, 19750.00, 42250.00, 'PROCEDENTE', 'Procedente bajo cobertura amplia'),
        (17, 4, '2026-07-06 09:00:00', 'SIN_RESPONSABILIDAD', 0.00, 440000.00, 46000.00, 394000.00, 'PROCEDENTE', 'Robo total acreditado ante MP'),
        (18, 2, '2026-07-23 13:15:00', 'ASEGURADO', 100.00, 48000.00, 0.00, 0.00, 'IMPROCEDENTE', 'Uso comercial en plataforma no declarado en póliza particular'),
        (19, 4, '2026-08-10 14:45:00', 'TERCERO', 0.00, 71000.00, 0.00, 71000.00, 'PROCEDENTE', 'Tercero identificado con póliza vigente'),
        (20, 2, '2026-08-28 11:10:00', 'ASEGURADO', 100.00, 38500.00, 0.00, 38500.00, 'PROCEDENTE', 'Indemnización RC a tercero afectado'),
        (21, 3, '2026-09-12 16:00:00', 'ASEGURADO', 100.00, 305000.00, 41000.00, 264000.00, 'PROCEDENTE', 'Aprobado en espera de programación de pago'),
        (22, 2, '2026-09-29 12:30:00', 'SIN_RESPONSABILIDAD', 0.00, 52000.00, 28000.00, 24000.00, 'PENDIENTE_DOCUMENTOS', 'Falta cotización definitiva de agencia'),
        (23, 4, '2026-10-11 10:45:00', 'COMPARTIDA', 50.00, 84000.00, 35500.00, 48500.00, 'PROCEDENTE', 'Valuación aprobada; pendiente de finiquito')
    ]
    cursor.executemany(
        "INSERT INTO EVALUACIONES (siniestro_id, ajustador_id, fecha_evaluacion, responsabilidad, porcentaje_culpa, monto_valuado_danos, deducible_aplicado, monto_aprobado, dictamen, observaciones) VALUES (?,?,?,?,?,?,?,?,?,?)",
        evaluaciones_data
    )

    pagos_data = [
        ('PAG-2024-001', 1, 1, '2024-04-25', 27000.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2024-002', 2, 2, '2024-09-28', 7360.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2025-003', 3, 3, '2025-03-18', 18500.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2025-004', 4, 4, '2025-05-02', 27000.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2025-005', 5, 5, '2025-07-05', 34500.00, 'TRANSFERENCIA', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2025-006', 6, 6, '2025-07-22', 30500.00, 'TRANSFERENCIA', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2025-007', 8, 8, '2025-09-30', 378000.00, 'TRANSFERENCIA', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2025-008', 9, 9, '2025-11-12', 76000.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2025-009', 10, 10, '2025-12-08', 352000.00, 'TRANSFERENCIA', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-010', 11, 11, '2026-02-20', 50000.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-011', 12, 12, '2026-03-29', 69750.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-012', 13, 13, '2026-04-08', 92000.00, 'CHEQUE', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-013', 14, 14, '2026-05-25', 45000.00, 'PAGO_DIRECTO_TALLER', 'ANTICIPO', 'LIQUIDADO'),
        ('PAG-2026-014', 14, 14, '2026-06-15', 14000.00, 'TRANSFERENCIA', 'REEMBOLSO_GRUA', 'LIQUIDADO'),
        ('PAG-2026-015', 15, 15, '2026-06-12', 13200.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-016', 16, 16, '2026-07-02', 42250.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-017', 17, 17, '2026-07-24', 394000.00, 'TRANSFERENCIA', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-018', 19, 19, '2026-08-22', 71000.00, 'PAGO_DIRECTO_TALLER', 'INDEMNIZACION_TOTAL', 'LIQUIDADO'),
        ('PAG-2026-019', 20, 20, '2026-09-08', 38500.00, 'TRANSFERENCIA', 'INDEMNIZACION_TOTAL', 'LIQUIDADO')
    ]
    cursor.executemany(
        "INSERT INTO PAGOS (referencia_pago, siniestro_id, evaluacion_id, fecha_pago, monto_pagado, metodo_pago, tipo_pago, estado_pago) VALUES (?,?,?,?,?,?,?,?)",
        pagos_data
    )
    conn.commit()


def crear_vistas(cursor: sqlite3.Cursor) -> None:
    """Crea vistas analíticas evitando errores de agregación con SUM(DISTINCT)."""
    views_setup = """
    CREATE VIEW IF NOT EXISTS VW_RESUMEN_POLIZAS_CLIENTES AS
    SELECT
        p.poliza_id, p.numero_poliza,
        (c.nombre || ' ' || c.apellido_paterno) AS titular,
        c.estado_residencia,
        (v.marca || ' ' || v.modelo || ' ' || v.anio) AS vehiculo,
        ts.nombre_producto, p.prima_neta_anual, p.estado_poliza
    FROM POLIZAS p
    INNER JOIN CLIENTES c ON p.cliente_id = c.cliente_id
    INNER JOIN VEHICULOS v ON p.vehiculo_id = v.vehiculo_id
    INNER JOIN TIPOS_SEGURO ts ON p.tipo_seguro_id = ts.tipo_seguro_id;

    CREATE VIEW IF NOT EXISTS VW_SINIESTROS_EVALUACIONES AS
    SELECT
        s.folio_siniestro, p.numero_poliza, ts.nombre_tipo,
        s.fecha_ocurrencia, s.monto_reclamado, s.estado_siniestro,
        a.nombre_completo AS ajustador, e.dictamen, e.monto_aprobado,
        COALESCE(SUM(pg.monto_pagado), 0.00) AS total_pagado
    FROM SINIESTROS s
    INNER JOIN POLIZAS p ON s.poliza_id = p.poliza_id
    INNER JOIN TIPOS_SINIESTRO ts ON s.tipo_siniestro_id = ts.tipo_siniestro_id
    LEFT JOIN EVALUACIONES e ON s.siniestro_id = e.siniestro_id
    LEFT JOIN AJUSTADORES a ON e.ajustador_id = a.ajustador_id
    LEFT JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id AND pg.estado_pago = 'LIQUIDADO'
    GROUP BY s.siniestro_id, s.folio_siniestro, p.numero_poliza, ts.nombre_tipo,
             s.fecha_ocurrencia, s.monto_reclamado, s.estado_siniestro,
             a.nombre_completo, e.dictamen, e.monto_aprobado;

    CREATE VIEW IF NOT EXISTS VW_DESEMPENO_ACTUARIAL_PRODUCTO AS
    WITH primas_prod AS (
        SELECT tipo_seguro_id, COUNT(*) AS polizas_expuestas, SUM(prima_neta_anual) AS primas_emitidas
        FROM POLIZAS
        WHERE estado_poliza <> 'CANCELADA'
        GROUP BY tipo_seguro_id
    ),
    siniestros_prod AS (
        SELECT p.tipo_seguro_id,
               COUNT(DISTINCT s.siniestro_id) AS total_siniestros,
               COALESCE(SUM(pg.monto_pagado), 0.00) AS total_indemnizado
        FROM POLIZAS p
        LEFT JOIN SINIESTROS s ON p.poliza_id = s.poliza_id
        LEFT JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id AND pg.estado_pago = 'LIQUIDADO'
        WHERE p.estado_poliza <> 'CANCELADA'
        GROUP BY p.tipo_seguro_id
    )
    SELECT
        ts.nombre_producto,
        pr.polizas_expuestas,
        pr.primas_emitidas,
        sp.total_siniestros,
        sp.total_indemnizado,
        ROUND((sp.total_indemnizado / pr.primas_emitidas) * 100.0, 2) AS indice_siniestralidad_pct
    FROM TIPOS_SEGURO ts
    INNER JOIN primas_prod pr ON ts.tipo_seguro_id = pr.tipo_seguro_id
    INNER JOIN siniestros_prod sp ON ts.tipo_seguro_id = sp.tipo_seguro_id;
    """
    for stmt in views_setup.split(";"):
        if stmt.strip():
            cursor.execute(stmt)


def ejecutar_consultas_actuariales(conn: sqlite3.Connection) -> dict:
    """Ejecuta las 20 consultas analíticas y actuariales del sistema."""
    consultas = {
        "C01_Clientes_Multipoliza": """
            SELECT c.cliente_id, (c.nombre || ' ' || c.apellido_paterno) AS cliente,
                   c.estado_residencia, COUNT(p.poliza_id) AS total_polizas,
                   SUM(p.prima_neta_anual) AS prima_acumulada
            FROM CLIENTES c INNER JOIN POLIZAS p ON c.cliente_id = p.cliente_id
            GROUP BY c.cliente_id, c.nombre, c.apellido_paterno, c.estado_residencia
            HAVING COUNT(p.poliza_id) >= 2
            ORDER BY total_polizas DESC, prima_acumulada DESC;
        """,
        "C02_Estado_Polizas": """
            SELECT estado_poliza, COUNT(*) AS cantidad_polizas,
                   ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM POLIZAS), 2) AS porcentaje_cartera,
                   SUM(prima_neta_anual) AS primas_totales
            FROM POLIZAS GROUP BY estado_poliza ORDER BY cantidad_polizas DESC;
        """,
        "C03_Distribucion_Productos": """
            SELECT ts.nombre_producto, COUNT(p.poliza_id) AS total_polizas,
                   ROUND(AVG(p.prima_neta_anual), 2) AS prima_promedio,
                   SUM(p.prima_neta_anual) AS prima_acumulada
            FROM TIPOS_SEGURO ts LEFT JOIN POLIZAS p ON ts.tipo_seguro_id = p.tipo_seguro_id
            GROUP BY ts.tipo_seguro_id, ts.nombre_producto ORDER BY total_polizas DESC;
        """,
        "C04_Siniestros_Por_Tipo": """
            SELECT ts.nombre_tipo, ts.categoria_riesgo,
                   COUNT(s.siniestro_id) AS total_siniestros,
                   COALESCE(SUM(s.monto_reclamado), 0.00) AS monto_reclamado,
                   COALESCE(SUM(pg.monto_pagado), 0.00) AS monto_pagado
            FROM TIPOS_SINIESTRO ts
            LEFT JOIN SINIESTROS s ON ts.tipo_siniestro_id = s.tipo_siniestro_id
            LEFT JOIN (
                SELECT siniestro_id, SUM(monto_pagado) AS monto_pagado
                FROM PAGOS WHERE estado_pago = 'LIQUIDADO' GROUP BY siniestro_id
            ) pg ON s.siniestro_id = pg.siniestro_id
            GROUP BY ts.tipo_siniestro_id, ts.nombre_tipo, ts.categoria_riesgo
            ORDER BY total_siniestros DESC;
        """,
        "C05_Siniestros_Mensuales": """
            SELECT strftime('%Y', fecha_ocurrencia) AS anio,
                   strftime('%m', fecha_ocurrencia) AS mes,
                   COUNT(*) AS num_siniestros,
                   SUM(monto_reclamado) AS monto_reclamado_mes
            FROM SINIESTROS GROUP BY anio, mes ORDER BY anio ASC, mes ASC;
        """,
        "C06_Pagos_Por_Metodo": """
            SELECT metodo_pago, COUNT(*) AS total_pagos,
                   SUM(monto_pagado) AS monto_total_liquidado,
                   ROUND(SUM(monto_pagado) * 100.0 / (SELECT SUM(monto_pagado) FROM PAGOS WHERE estado_pago = 'LIQUIDADO'), 2) AS porcentaje_monto
            FROM PAGOS WHERE estado_pago = 'LIQUIDADO'
            GROUP BY metodo_pago ORDER BY monto_total_liquidado DESC;
        """,
        "C07_Estadisticos_Siniestros_Pagados": """
            SELECT COUNT(DISTINCT s.siniestro_id) AS siniestros_indemnizados,
                   SUM(pg.monto_pagado) AS total_indemnizado,
                   ROUND(SUM(pg.monto_pagado) / COUNT(DISTINCT s.siniestro_id), 2) AS costo_promedio_siniestro,
                   MAX(pg.monto_pagado) AS pago_individual_maximo,
                   MIN(pg.monto_pagado) AS pago_individual_minimo
            FROM SINIESTROS s INNER JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id
            WHERE pg.estado_pago = 'LIQUIDADO';
        """,
        "C08_Siniestros_Pendientes": """
            SELECT s.folio_siniestro, p.numero_poliza, DATE(s.fecha_ocurrencia) AS fecha_evento,
                   s.estado_siniestro, s.monto_reclamado,
                   CAST(julianday('2026-12-03') - julianday(DATE(s.fecha_ocurrencia)) AS INTEGER) AS dias_transcurridos
            FROM SINIESTROS s INNER JOIN POLIZAS p ON s.poliza_id = p.poliza_id
            WHERE s.estado_siniestro IN ('REPORTADO', 'EN_EVALUACION', 'APROBADO', 'PAGADO_PARCIAL')
            ORDER BY s.fecha_ocurrencia ASC;
        """,
        "C09_Reclamaciones_Rechazadas": """
            SELECT s.folio_siniestro, ts.nombre_tipo, s.monto_reclamado,
                   COALESCE(a.nombre_completo, 'Rechazo Administrativo') AS ajustador,
                   COALESCE(e.observaciones, s.descripcion_hechos) AS motivo_rechazo
            FROM SINIESTROS s
            INNER JOIN TIPOS_SINIESTRO ts ON s.tipo_siniestro_id = ts.tipo_siniestro_id
            LEFT JOIN EVALUACIONES e ON s.siniestro_id = e.siniestro_id
            LEFT JOIN AJUSTADORES a ON e.ajustador_id = a.ajustador_id
            WHERE s.estado_siniestro = 'RECHAZADO'
            ORDER BY s.monto_reclamado DESC;
        """,
        "C10_Top5_Vehiculos_Costosos": """
            SELECT (v.marca || ' ' || v.modelo || ' (' || v.anio || ')') AS vehiculo,
                   v.placas, v.tipo_vehiculo,
                   COUNT(DISTINCT s.siniestro_id) AS num_siniestros,
                   COALESCE(SUM(pg.monto_pagado), 0.00) AS costo_acumulado
            FROM VEHICULOS v
            INNER JOIN SINIESTROS s ON v.vehiculo_id = s.vehiculo_id
            LEFT JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id AND pg.estado_pago = 'LIQUIDADO'
            GROUP BY v.vehiculo_id, v.marca, v.modelo, v.anio, v.placas, v.tipo_vehiculo
            HAVING costo_acumulado > 0 ORDER BY costo_acumulado DESC LIMIT 5;
        """,
        "C11_Carga_Ajustadores": """
            SELECT a.nombre_completo, a.region_asignada,
                   COUNT(e.evaluacion_id) AS total_evaluaciones,
                   SUM(CASE WHEN e.dictamen = 'PROCEDENTE' THEN 1 ELSE 0 END) AS procedentes,
                   ROUND(COALESCE(AVG(e.monto_aprobado), 0.00), 2) AS monto_aprobado_promedio
            FROM AJUSTADORES a LEFT JOIN EVALUACIONES e ON a.ajustador_id = e.ajustador_id
            GROUP BY a.ajustador_id, a.nombre_completo, a.region_asignada
            ORDER BY total_evaluaciones DESC;
        """,
        "C12_Polizas_Multisiniestro": """
            SELECT p.numero_poliza, (c.nombre || ' ' || c.apellido_paterno) AS asegurado,
                   p.estado_poliza, COUNT(s.siniestro_id) AS num_siniestros,
                   SUM(s.monto_reclamado) AS total_reclamado
            FROM POLIZAS p
            INNER JOIN CLIENTES c ON p.cliente_id = c.cliente_id
            INNER JOIN SINIESTROS s ON p.poliza_id = s.poliza_id
            GROUP BY p.poliza_id, p.numero_poliza, c.nombre, c.apellido_paterno, p.estado_poliza
            HAVING COUNT(s.siniestro_id) > 1
            ORDER BY num_siniestros DESC, total_reclamado DESC;
        """,
        "C13_Evolucion_Anual": """
            SELECT strftime('%Y', s.fecha_ocurrencia) AS anio,
                   COUNT(DISTINCT s.siniestro_id) AS total_siniestros,
                   SUM(s.monto_reclamado) AS monto_reclamado,
                   COALESCE(SUM(pg.monto_pagado), 0.00) AS monto_pagado
            FROM SINIESTROS s
            LEFT JOIN (
                SELECT siniestro_id, SUM(monto_pagado) AS monto_pagado
                FROM PAGOS WHERE estado_pago = 'LIQUIDADO' GROUP BY siniestro_id
            ) pg ON s.siniestro_id = pg.siniestro_id
            GROUP BY anio ORDER BY anio ASC;
        """,
        "C14_Primas_vs_Indemnizaciones": """
            WITH primas_tipo AS (
                SELECT tipo_seguro_id, COUNT(*) AS polizas_emitidas, SUM(prima_neta_anual) AS primas_totales
                FROM POLIZAS WHERE estado_poliza <> 'CANCELADA' GROUP BY tipo_seguro_id
            ),
            pagos_tipo AS (
                SELECT p.tipo_seguro_id, COALESCE(SUM(pg.monto_pagado), 0.00) AS indemnizaciones_pagadas
                FROM POLIZAS p
                LEFT JOIN SINIESTROS s ON p.poliza_id = s.poliza_id
                LEFT JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id AND pg.estado_pago = 'LIQUIDADO'
                WHERE p.estado_poliza <> 'CANCELADA' GROUP BY p.tipo_seguro_id
            )
            SELECT ts.nombre_producto, pr.polizas_emitidas, pr.primas_totales,
                   pa.indemnizaciones_pagadas,
                   (pr.primas_totales - pa.indemnizaciones_pagadas) AS resultado_tecnico_bruto
            FROM TIPOS_SEGURO ts
            INNER JOIN primas_tipo pr ON ts.tipo_seguro_id = pr.tipo_seguro_id
            INNER JOIN pagos_tipo pa ON ts.tipo_seguro_id = pa.tipo_seguro_id
            ORDER BY resultado_tecnico_bruto ASC;
        """,
        "C15_Frecuencia_Siniestros": """
            SELECT ts.nombre_producto,
                   COUNT(DISTINCT p.poliza_id) AS polizas_expuestas,
                   COUNT(DISTINCT s.siniestro_id) AS siniestros_reportados,
                   ROUND(CAST(COUNT(DISTINCT s.siniestro_id) AS REAL) / COUNT(DISTINCT p.poliza_id), 4) AS frecuencia_siniestros
            FROM TIPOS_SEGURO ts
            INNER JOIN POLIZAS p ON ts.tipo_seguro_id = p.tipo_seguro_id
            LEFT JOIN SINIESTROS s ON p.poliza_id = s.poliza_id
            WHERE p.estado_poliza <> 'CANCELADA'
            GROUP BY ts.tipo_seguro_id, ts.nombre_producto
            ORDER BY frecuencia_siniestros DESC;
        """,
        "C16_Severidad_Promedio": """
            SELECT ts.nombre_producto,
                   COUNT(DISTINCT s.siniestro_id) AS siniestros_pagados,
                   SUM(pg.monto_pagado) AS monto_total_pagado,
                   ROUND(SUM(pg.monto_pagado) / COUNT(DISTINCT s.siniestro_id), 2) AS severidad_promedio
            FROM TIPOS_SEGURO ts
            INNER JOIN POLIZAS p ON ts.tipo_seguro_id = p.tipo_seguro_id
            INNER JOIN SINIESTROS s ON p.poliza_id = s.poliza_id
            INNER JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id
            WHERE pg.estado_pago = 'LIQUIDADO'
            GROUP BY ts.tipo_seguro_id, ts.nombre_producto
            ORDER BY severidad_promedio DESC;
        """,
        "C17_Indice_Siniestralidad": """
            WITH primas_tipo AS (
                SELECT tipo_seguro_id, SUM(prima_neta_anual) AS primas_emitidas
                FROM POLIZAS WHERE estado_poliza <> 'CANCELADA' GROUP BY tipo_seguro_id
            ),
            pagos_tipo AS (
                SELECT p.tipo_seguro_id, COALESCE(SUM(pg.monto_pagado), 0.00) AS total_pagado
                FROM POLIZAS p
                LEFT JOIN SINIESTROS s ON p.poliza_id = s.poliza_id
                LEFT JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id AND pg.estado_pago = 'LIQUIDADO'
                WHERE p.estado_poliza <> 'CANCELADA' GROUP BY p.tipo_seguro_id
            )
            SELECT ts.nombre_producto, pr.primas_emitidas, pa.total_pagado,
                   ROUND((pa.total_pagado / pr.primas_emitidas) * 100.0, 2) AS indice_siniestralidad_pct
            FROM TIPOS_SEGURO ts
            INNER JOIN primas_tipo pr ON ts.tipo_seguro_id = pr.tipo_seguro_id
            INNER JOIN pagos_tipo pa ON ts.tipo_seguro_id = pa.tipo_seguro_id
            ORDER BY indice_siniestralidad_pct DESC;
        """,
        "C18_Prima_Pura_Riesgo": """
            WITH primas_prod AS (
                SELECT tipo_seguro_id,
                       COUNT(*) AS polizas_expuestas,
                       ROUND(AVG(prima_neta_anual), 2) AS prima_comercial_promedio
                FROM POLIZAS
                WHERE estado_poliza <> 'CANCELADA'
                GROUP BY tipo_seguro_id
            ),
            pagos_prod AS (
                SELECT p.tipo_seguro_id,
                       COALESCE(SUM(pg.monto_pagado), 0.00) AS total_pagado
                FROM POLIZAS p
                LEFT JOIN SINIESTROS s ON p.poliza_id = s.poliza_id
                LEFT JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id AND pg.estado_pago = 'LIQUIDADO'
                WHERE p.estado_poliza <> 'CANCELADA'
                GROUP BY p.tipo_seguro_id
            )
            SELECT ts.nombre_producto, pr.polizas_expuestas, pr.prima_comercial_promedio,
                   ROUND(pa.total_pagado / pr.polizas_expuestas, 2) AS prima_pura_estimada
            FROM TIPOS_SEGURO ts
            INNER JOIN primas_prod pr ON ts.tipo_seguro_id = pr.tipo_seguro_id
            INNER JOIN pagos_prod pa ON ts.tipo_seguro_id = pa.tipo_seguro_id
            ORDER BY prima_pura_estimada DESC;
        """,
        "C19_Desempeno_Por_Cobertura": """
            WITH primas_cob AS (
                SELECT cobertura_id, COUNT(DISTINCT poliza_id) AS polizas_cubiertas, SUM(prima_cobertura) AS prima_asignada
                FROM POLIZA_COBERTURA GROUP BY cobertura_id
            ),
            pagos_cob AS (
                SELECT ts.cobertura_principal_id AS cobertura_id,
                       COUNT(DISTINCT s.siniestro_id) AS siniestros_asociados,
                       COALESCE(SUM(pg.monto_pagado), 0.00) AS monto_indemnizado
                FROM TIPOS_SINIESTRO ts
                LEFT JOIN SINIESTROS s ON ts.tipo_siniestro_id = s.tipo_siniestro_id
                LEFT JOIN PAGOS pg ON s.siniestro_id = pg.siniestro_id AND pg.estado_pago = 'LIQUIDADO'
                GROUP BY ts.cobertura_principal_id
            )
            SELECT c.codigo_cobertura, c.nombre_cobertura, pr.polizas_cubiertas,
                   pr.prima_asignada, COALESCE(pa.siniestros_asociados, 0) AS siniestros,
                   COALESCE(pa.monto_indemnizado, 0.00) AS monto_indemnizado
            FROM COBERTURAS c
            INNER JOIN primas_cob pr ON c.cobertura_id = pr.cobertura_id
            LEFT JOIN pagos_cob pa ON c.cobertura_id = pa.cobertura_id
            ORDER BY monto_indemnizado DESC;
        """,
        "C20_Resumen_Ejecutivo_Global": """
            SELECT
                (SELECT COUNT(*) FROM CLIENTES) AS total_clientes,
                (SELECT COUNT(*) FROM VEHICULOS) AS total_vehiculos,
                (SELECT COUNT(*) FROM POLIZAS WHERE estado_poliza = 'VIGENTE') AS polizas_vigentes,
                (SELECT SUM(prima_neta_anual) FROM POLIZAS WHERE estado_poliza <> 'CANCELADA') AS primas_emitidas,
                (SELECT COUNT(*) FROM SINIESTROS) AS total_siniestros,
                (SELECT SUM(monto_pagado) FROM PAGOS WHERE estado_pago = 'LIQUIDADO') AS total_indemnizado,
                ROUND(
                    (SELECT SUM(monto_pagado) FROM PAGOS WHERE estado_pago = 'LIQUIDADO') * 100.0 /
                    (SELECT SUM(prima_neta_anual) FROM POLIZAS WHERE estado_poliza <> 'CANCELADA'), 2
                ) AS siniestralidad_global_pct;
        """
    }

    resultados = {}
    for nombre, sql in consultas.items():
        df = pd.read_sql_query(sql, conn)
        resultados[nombre] = df
        mostrar_tabla(nombre, df)
    return resultados


def generar_graficos(resultados: dict, out_dir: Path) -> None:
    """Genera visualizaciones actuariales de severidad por causa y primas vs indemnizaciones."""
    out_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.sans-serif"] = "DejaVu Sans"
    plt.rcParams["axes.edgecolor"] = "#CCCCCC"

    # Gráfico 1: Indemnizaciones por tipo de siniestro
    df_tipo = resultados["C04_Siniestros_Por_Tipo"].sort_values("monto_pagado", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=180)
    bars = ax.barh(df_tipo["nombre_tipo"], df_tipo["monto_pagado"] / 1000.0, color="#1F3A60", height=0.6)
    for bar, (_, row) in zip(bars, df_tipo.iterrows()):
        val = row["monto_pagado"] / 1000.0
        ax.text(val + 12, bar.get_y() + bar.get_height() / 2,
                f"${val:,.1f}k ({int(row['total_siniestros'])} sin.)",
                va="center", fontsize=9, fontweight="bold", color="#222222")
    ax.set_xlim(0, 960)
    ax.set_xlabel("Indemnizaciones Liquidadas (Miles de MXN)", fontweight="bold")
    ax.set_title("Indemnización Acumulada y Frecuencia por Tipo de Siniestro", fontweight="bold", color="#1F3A60", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(out_dir / "indemnizacion_por_tipo.png")
    plt.close()

    # Gráfico 2: Primas vs Indemnizaciones por producto
    df_prod = resultados["C14_Primas_vs_Indemnizaciones"]
    x = range(len(df_prod))
    width = 0.36
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=180)
    b1 = ax.bar([i - width / 2 for i in x], df_prod["primas_totales"] / 1000.0, width, label="Primas Emitidas", color="#2B547E")
    b2 = ax.bar([i + width / 2 for i in x], df_prod["indemnizaciones_pagadas"] / 1000.0, width, label="Indemnizaciones Pagadas", color="#C0392B")
    for b in b1:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 15, f"${h:,.0f}k", ha="center", fontsize=8.5, fontweight="bold", color="#2B547E")
    for b in b2:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 15, f"${h:,.0f}k", ha="center", fontsize=8.5, fontweight="bold", color="#C0392B")
    ax.set_xticks(list(x))
    ax.set_xticklabels(df_prod["nombre_producto"], rotation=12)
    ax.set_ylim(0, 980)
    ax.set_ylabel("Monto (Miles de MXN)", fontweight="bold")
    ax.set_title("Primas Emitidas vs. Indemnizaciones Pagadas por Producto", fontweight="bold", color="#1F3A60", pad=12)
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    plt.savefig(out_dir / "primas_vs_indemnizaciones.png")
    plt.close()


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    out_dir = base_dir / "outputs"
    data_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    db_path = data_dir / "aseguradora_siniestros.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    crear_esquema(cursor)
    poblar_datos(cursor, conn)
    crear_vistas(cursor)

    df_vista = pd.read_sql_query("SELECT * FROM VW_DESEMPENO_ACTUARIAL_PRODUCTO", conn)
    mostrar_tabla("VISTA CORREGIDA: VW_DESEMPENO_ACTUARIAL_PRODUCTO", df_vista)

    resultados = ejecutar_consultas_actuariales(conn)
    resultados["C20_Resumen_Ejecutivo_Global"].to_csv(out_dir / "resumen_ejecutivo_actuarial.csv", index=False)
    generar_graficos(resultados, out_dir)
    conn.close()
    print(f"\nBase SQLite persistida en: {db_path}")
    print(f"Gráficos y resumen exportados en: {out_dir}")


if __name__ == "__main__":
    main()
