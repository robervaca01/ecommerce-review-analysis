import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

# --- Configuración Inicial ---
BASE_URL = "http://books.toscrape.com/catalogue/"
current_page_url = BASE_URL + "page-1.html"
all_books_data = [] # Lista para almacenar los datos de todos los libros

# --- Bucle de Scraping a través de las Páginas ---
page_number = 1
while True:
    print(f"Scrapeando página: {page_number}...")
    
    # Realizamos la petición HTTP
    response = requests.get(current_page_url)
    
    # Si la página no existe (código 404), detenemos el bucle
    if response.status_code != 200:
        print("Se ha llegado al final. Deteniendo el scraper.")
        break
    
    # Parseamos el contenido HTML
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Encontramos todos los contenedores de libros
    books = soup.find_all('article', class_='product_pod')
    
    # Extraemos los datos de cada libro en la página actual
    for book in books:
        title = book.h3.a['title']
        price = book.find('p', class_='price_color').text.strip()
        # La calificación está en la clase del <p>, ej: "star-rating Three"
        # Obtenemos la segunda clase y la guardamos.
        rating = book.p['class'][1] 
        
        all_books_data.append({
            "Title": title,
            "Price": price,
            "Rating": rating
        })
    
    # Buscamos el enlace a la siguiente página
    next_button = soup.find('li', class_='next')
    if not next_button:
        print("No se encontró el botón 'siguiente'. Deteniendo el scraper.")
        break
    
    # Construimos la URL de la siguiente página
    next_page_relative_url = next_button.a['href']
    current_page_url = BASE_URL + next_page_relative_url
    
    page_number += 1
    
    # Pausa ética: esperamos 1 segundo antes de la siguiente petición
    time.sleep(1)

# --- Guardado de Datos ---
print("\nScraping completado. Guardando datos en un archivo CSV...")
df = pd.DataFrame(all_books_data)

# Limpieza de datos
df['Price'] = df['Price'].str.replace('£', '').astype(float) # Convertimos el precio a número
rating_map = {'One': 1, 'Two': 2, 'Three': 3, 'Four': 4, 'Five': 5}
df['Rating'] = df['Rating'].map(rating_map) # Convertimos la calificación a número

# Guardamos el DataFrame en un archivo CSV en la carpeta 'data'
output_path = 'data/scraped_books.csv'
df.to_csv(output_path, index=False)

print(f"Datos guardados exitosamente en '{output_path}'. Se encontraron {len(df)} libros.")