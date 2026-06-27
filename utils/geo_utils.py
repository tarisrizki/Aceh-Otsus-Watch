"""
Utilitas geospasial untuk peta Aceh.
Menggunakan GeoPandas dan Folium.
"""
import json
from pathlib import Path
import geopandas as gpd
import folium
import polars as pl


GEO_PATH = Path("data/raw/geo/aceh_kabupaten.geojson")


def load_geo_aceh() -> gpd.GeoDataFrame | None:
    """Load GeoJSON kabupaten Aceh."""
    if not GEO_PATH.exists():
        print(f"GeoJSON tidak ditemukan: {GEO_PATH}")
        print("Download dari: https://github.com/superpikar/indonesia-geojson")
        return None
    try:
        gdf = gpd.read_file(GEO_PATH)
        # Filter hanya Aceh jika file berisi seluruh Indonesia
        if "Prov" in gdf.columns:
            gdf = gdf[gdf["Prov"] == "Aceh"]
        return gdf
    except Exception as e:
        print(f"Error loading GeoJSON: {e}")
        return None


def create_choropleth_map(
    data_df: pl.DataFrame,
    value_col: str,
    kabupaten_col: str = "kabupaten",
    title: str = "Peta Aceh",
    color_scale: str = "YlOrRd",
) -> folium.Map | None:
    """
    Buat peta choropleth Aceh.

    Args:
        data_df: DataFrame dengan kolom kabupaten dan nilai
        value_col: nama kolom nilai yang akan divisualisasikan
        kabupaten_col: nama kolom kabupaten
        title: judul peta
        color_scale: Branca colorscale (YlOrRd, RdYlGn, Blues, dll.)

    Returns:
        folium.Map object atau None jika GeoJSON tidak tersedia
    """
    gdf = load_geo_aceh()
    if gdf is None:
        return None

    # Buat base map centered di Aceh
    m = folium.Map(
        location=[4.5, 96.7],
        zoom_start=7,
        tiles="CartoDB positron",
    )

    # Merge data dengan GeoJSON
    data_pd = data_df.to_pandas()

    # Cari kolom nama di GeoJSON (biasanya 'Kabupaten', 'NAME', 'KABKOT', dll.)
    name_col = None
    for col in ["Kabupaten", "NAME", "KABKOT", "name", "kabupaten"]:
        if col in gdf.columns:
            name_col = col
            break

    if name_col is None:
        print("Kolom nama kabupaten tidak ditemukan di GeoJSON")
        return m

    # Choropleth layer
    folium.Choropleth(
        geo_data=gdf.to_json(),
        name=title,
        data=data_pd,
        columns=[kabupaten_col, value_col],
        key_on=f"feature.properties.{name_col}",
        fill_color=color_scale,
        fill_opacity=0.7,
        line_opacity=0.5,
        legend_name=title,
        nan_fill_color="white",
    ).add_to(m)

    # Tooltip layer
    folium.GeoJson(
        gdf,
        tooltip=folium.GeoJsonTooltip(
            fields=[name_col],
            aliases=["Kabupaten/Kota:"],
        ),
    ).add_to(m)

    folium.LayerControl().add_to(m)
    return m
