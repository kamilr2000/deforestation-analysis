# Analiza zmian terenu deforestacji na podstawie zdjęć RGB oraz zdjęć wielokanałowych

## 1. Cel projektu

Celem projektu była analiza zmian zasięgu terenów zalesionych (deforestacji) w regionie Cancún (Meksyk) na podstawie danych wieloczasowych z lat:

- 1985
- 1993
- 2001
- 2011

Analiza została wykonana dwiema ścieżkami:

1. na obrazach RGB (indeksy: VARI, GLI, VIGREEN),
2. na obrazach wielokanałowych GeoTIFF (indeks NDVI).

---

## 2. Dane wejściowe

- Obrazy RGB: folder [images/](images/)
- Obrazy wielokanałowe Landsat (GeoTIFF): folder [images_geotiff/](images_geotiff/)

Przybliżony obszar analizy (z metadanych GeoTIFF):

- lon: od -87.1101 do -86.8166
- lat: od 21.0745 do 21.2513
- powierzchnia: ~600 km²

---

## 3. Metodyka – część RGB

Implementacja: [src/vegetation_indices.py](src/vegetation_indices.py), [src/11-vegetation-indices.py](src/11-vegetation-indices.py)

### 3.1 Wstępna wizualizacja

- Oryginalna kompozycja RGB (2x2): [output/RGB_oryginalne.png](output/RGB_oryginalne.png)
- Kompozycja RGB po wyrównaniu histogramu w przestrzeni HSV (tylko do wizualizacji): [output/RGB_wyrownanie_histogramu.png](output/RGB_wyrownanie_histogramu.png)

### 3.2 Indeksy roślinności (RGB)

Obliczono trzy wskaźniki:

- VARI = (G - R) / (G + R - B)
- GLI = (2G - R - B) / (2G + R + B)
- VIGREEN = (G - R) / (G + R)

Wizualizacje indeksów wykonano z normalizacją opartą o wartości empiryczne (2. i 98. percentyl).

- VARI: [output/VARI_porownanie.png](output/VARI_porownanie.png)
- GLI: [output/GLI_porownanie.png](output/GLI_porownanie.png)
- VIGREEN: [output/VIGREEN_porownanie.png](output/VIGREEN_porownanie.png)

### 3.3 Progowanie i binarne maski roślinności

Progi empiryczne:

- VARI: 0.04
- GLI: 0.07
- VIGREEN: 0.04

Maski binarne (zielony = roślinność):

- [output/VARI_progowanie.png](output/VARI_progowanie.png)
- [output/GLI_progowanie.png](output/GLI_progowanie.png)
- [output/VIGREEN_progowanie.png](output/VIGREEN_progowanie.png)

### 3.4 Trend zmian zalesienia (RGB)

Wykres procentowego udziału powierzchni leśnej (1985–2011):

- [output/wylesianie_trend.png](output/wylesianie_trend.png)

![Wylesianie RGB](output/wylesianie_trend.png)

---

## 4. Metodyka – część wielospektralna (NDVI)

Implementacja: [src/landsat_ndvi.py](src/landsat_ndvi.py), [src/12-landsat-ndvi.py](src/12-landsat-ndvi.py)

### 4.1 Obliczenie NDVI

Wykorzystano pasma Landsat:

- Red: B3
- NIR: B4

Równanie:

- NDVI = (NIR - Red) / (NIR + Red)

Mapy NDVI:

- porównanie 2x2: [output/NDVI_porownanie.png](output/NDVI_porownanie.png)
- roczne mapy: [output/NDVI_1985.png](output/NDVI_1985.png), [output/NDVI_1993.png](output/NDVI_1993.png), [output/NDVI_2001.png](output/NDVI_2001.png), [output/NDVI_2011.png](output/NDVI_2011.png)

Zapisy GeoTIFF NDVI:

- [output/ndvi_geotiff/NDVI_1985.tif](output/ndvi_geotiff/NDVI_1985.tif)
- [output/ndvi_geotiff/NDVI_1993.tif](output/ndvi_geotiff/NDVI_1993.tif)
- [output/ndvi_geotiff/NDVI_2001.tif](output/ndvi_geotiff/NDVI_2001.tif)
- [output/ndvi_geotiff/NDVI_2011.tif](output/ndvi_geotiff/NDVI_2011.tif)

### 4.2 Progowanie NDVI

Próg empiryczny:

- NDVI threshold: 0.50

Maski binarne (zielony = roślinność, biały = brak roślinności):

- porównanie 2x2: [output/NDVI_binary_porownanie.png](output/NDVI_binary_porownanie.png)
- roczne maski: [output/NDVI_binary_1985.png](output/NDVI_binary_1985.png), [output/NDVI_binary_1993.png](output/NDVI_binary_1993.png), [output/NDVI_binary_2001.png](output/NDVI_binary_2001.png), [output/NDVI_binary_2011.png](output/NDVI_binary_2011.png)

### 4.3 Trend zmian zasięgu roślinności (NDVI)

- [output/NDVI_trend.png](output/NDVI_trend.png)

![Trend NDVI](output/NDVI_trend.png)

---

## 5. Najważniejsze wnioski

- Zarówno analiza RGB, jak i NDVI wskazuje na trend spadkowy udziału terenów zalesionych.
- W latach 1985–1993 obserwowany jest względnie stabilny poziom pokrywy roślinnej.
- Najsilniejszy spadek następuje po 1993 roku (okres 1993–2011), co potwierdza postępującą deforestację.

---

## 6. Uruchamianie

Instalacja zależności:

```bash
pip install -r requirements.txt
```

Analiza RGB:

```bash
python src/11-vegetation-indices.py
```

Analiza NDVI:

```bash
python src/12-landsat-ndvi.py
```

Wyniki są zapisywane w folderze [output/](output/).