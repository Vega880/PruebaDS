import pandas as pd
from sqlalchemy import create_engine


usuario = "postgres"
contrasena = "Qwe.123*"
host = "localhost"
puerto = "5432"
base_datos = "postgres"
esquema = "RWventas"

ruta_csv = "ventas_limpio2.csv"


df = pd.read_csv(ruta_csv)


dic_paises = {
    # Colombia
    "Barranquilla": "Colombia",
    "Pereira": "Colombia",
    "Bucaramanga": "Colombia",
    "Cali": "Colombia",
    "Cartagena": "Colombia",
    "Medellin": "Colombia",
    "Bogota": "Colombia",

    # USA
    "New York": "USA",
    "Chicago": "USA",
    "Houston": "USA",
    "Los Angeles": "USA",
    "Miami": "USA",

    # España
    "Madrid": "España",
    "Valencia": "España",
    "Barcelona": "España",
    "Sevilla": "España",

    # Perú
    "Trujillo": "Peru",
    "Lima": "Peru",
    "Cusco": "Peru",
    "Arequipa": "Peru",

    # Argentina
    "Cordoba": "Argentina",
    "Mendoza": "Argentina",
    "Rosario": "Argentina",
    "Buenos Aires": "Argentina",

    # México
    "Puebla": "Mexico",
    "Monterrey": "Mexico",
    "Cuidad de Mexico": "Mexico",
    "Guadalajara": "Mexico",
    "Tijuana": "Mexico",

    # Chile
    "Concepcion": "Chile",
    "Antofagasta": "Chile",
    "Valparaiso": "Chile",
    "Santiago": "Chile",

    # Desconocida
    "Desconocida": "Desconocida"
}

# Agregar país a cada ciudad
df["Pais"] = df["Ciudad"].map(dic_paises).fillna("Desconocida")



# Pais
dim_pais = pd.DataFrame(df["Pais"].drop_duplicates()).reset_index(drop=True)
dim_pais["id_pais"] = dim_pais.index + 1

# Ciudad con id_pais
dim_ciudad = df[["Ciudad", "Pais"]].drop_duplicates().reset_index(drop=True)
dim_ciudad = dim_ciudad.merge(dim_pais, on="Pais")
dim_ciudad["id_ciudad"] = dim_ciudad.index + 1

# Producto
dim_producto = df[['Producto', 'Tipo_Producto']].drop_duplicates().reset_index(drop=True)
dim_producto['id_producto'] = dim_producto.index + 1

# Cliente
dim_cliente = df[['Tipo_Cliente']].drop_duplicates().reset_index(drop=True)
dim_cliente['id_cliente'] = dim_cliente.index + 1

# Venta
dim_venta = df[['Tipo_Venta']].drop_duplicates().reset_index(drop=True)
dim_venta['id_venta_tipo'] = dim_venta.index + 1

# Fecha
df['Fecha'] = pd.to_datetime(df['Fecha'])
dim_fecha = pd.DataFrame()
dim_fecha['Fecha'] = df['Fecha'].drop_duplicates().sort_values()
dim_fecha['id_fecha'] = range(1, len(dim_fecha) + 1)
dim_fecha['anio'] = dim_fecha['Fecha'].dt.year
dim_fecha['mes'] = dim_fecha['Fecha'].dt.month
dim_fecha['dia'] = dim_fecha['Fecha'].dt.day
dim_fecha['trimestre'] = dim_fecha['Fecha'].dt.quarter

fact = df.merge(dim_producto, on=['Producto', 'Tipo_Producto']) \
         .merge(dim_cliente, on=['Tipo_Cliente']) \
         .merge(dim_venta, on=['Tipo_Venta']) \
         .merge(dim_ciudad[['Ciudad', 'id_ciudad', 'id_pais']], on=['Ciudad']) \
         .merge(dim_fecha, on=['Fecha'])

fact = fact[['id_fecha', 'id_producto', 'id_cliente', 'id_venta_tipo', 'id_ciudad', 'id_pais',
             'Cantidad', 'Precio_Unitario', 'Descuento', 'Costo_Envio', 'Costo_Total']]


engine = create_engine(f"postgresql+psycopg2://{usuario}:{contrasena}@{host}:{puerto}/{base_datos}")

dim_pais.to_sql("DimPais", engine, schema=esquema, if_exists="replace", index=False)
dim_ciudad.to_sql("DimCiudad", engine, schema=esquema, if_exists="replace", index=False)
dim_producto.to_sql("DimProducto", engine, schema=esquema, if_exists="replace", index=False)
dim_cliente.to_sql("DimCliente", engine, schema=esquema, if_exists="replace", index=False)
dim_venta.to_sql("DimVenta", engine, schema=esquema, if_exists="replace", index=False)
dim_fecha.to_sql("DimFecha", engine, schema=esquema, if_exists="replace", index=False)
fact.to_sql("FactVentas", engine, schema=esquema, if_exists="replace", index=False)

print("\nModelo cargado correctamente:")
print(" - DimPais")
print(" - DimCiudad (con id_pais)")
print(" - FactVentas (con id_pais)")
