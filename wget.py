import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

EXTENSIONES_PERMITIDAS = {".jpg", ".jpeg", ".png", ".gif", ".pdf", ".css", ".js"}

def guardar_archivo(url, carpeta_destino):
  try:
    parsed_url = urlparse(url)
    nombre_archivo = os.path.basename(parsed_url.path)

    if not nombre_archivo:
      nombre_archivo = "index.html"

    ruta_completa = os.path.join(carpeta_destino, nombre_archivo)
  
    print(f"Descargando {nombre_archivo}...", end=" ")
    r = requests.get(url, stream=True, timeout=5)

    if r.status_code == 200:
      with open(ruta_completa, "wb") as f:
        for chunk in r.iter_content(1024):
          f.write(chunk)
      print("Completado")
    else:
      print(f"Error {r.status_code}")

  except Exception as e:
    print(f"Falló: {e}")


def wget(url_objetivo):
  dominio = urlparse(url_objetivo).netloc
  carpeta = f"{dominio.replace('.', '_')}"

  if not os.path.exists(carpeta):
    os.makedirs(carpeta)

  try:
    print("Descargando HTML...")
    respuesta = requests.get(url_objetivo)
    respuesta.raise_for_status()

    with open(os.path.join(carpeta, "index.html"), "w", encoding="utf-8") as f:
      f.write(respuesta.text)

    soup = BeautifulSoup(respuesta.text, "html.parser")

    etiquetas = soup.find_all(["img", "link", "script", "a"])

    recursos_encontrados = set()  

    print(f"Validando {len(etiquetas)} etiquetas...")

    for tag in etiquetas:
      enlace = tag.get("src") or tag.get("href")

      if not enlace:
        continue

      url_absoluta = urljoin(url_objetivo, enlace)

      if not url_absoluta.startswith("http"):
        continue

      path = urlparse(url_absoluta).path
      ext = os.path.splitext(path)[1].lower()

      if ext in EXTENSIONES_PERMITIDAS:
        recursos_encontrados.add(url_absoluta)

    print(f"Se encontraron {len(recursos_encontrados)} recursos válidos. Descargando...")

    for recurso in recursos_encontrados:
      guardar_archivo(recurso, carpeta)

  except Exception as e:
    print(f"Error: {e}")


if __name__ == "__main__":
  target = input("Introduce una URL ")
  wget(target)
