import asyncio
import aiohttp
from bs4 import BeautifulSoup
import pandas as pd

BASE_URL = "https://books.toscrape.com/catalogue/"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

async def recuperer_description_livre(session, href_titre):
    url_detaille = BASE_URL + href_titre.replace('../', '')
    
    try:
        async with session.get(url_detaille, headers=HEADERS) as response:
            if response.status == 200:
                html = await response.text()
                soup = BeautifulSoup(html, 'html.parser')
                article = soup.find("article", class_="product_page")
                e_description = article.find("p", class_=None)
                return e_description.text.strip() if e_description else "Pas de description"
            return "Erreur HTTP"
    except Exception as e:
        return f"Erreur : {e}"

async def scrap_page(session, i):
    """Scrape une page de liste et lance la récupération des descriptions en parallèle."""
    url_liste = f"https://books.toscrape.com/catalogue/page-{i}.html"
    page_data = []

    async with session.get(url_liste, headers=HEADERS) as response:
        if response.status == 200:
            print(f"Extraction de la page {i}...")
            html = await response.text()
            soup = BeautifulSoup(html, 'html.parser')
            livres = soup.find_all("article", class_="product_pod")

            tasks = []
            infos_de_base = []

            for livre in livres:

                titre = livre.find("h3").find("a")["title"]
                

                prix_text = livre.find("p", class_="price_color").text.replace('£', '')
                prix = float(prix_text)

                stock = livre.find("p", class_="instock availability").text.strip()
                

                href = livre.find("h3").find("a").get("href")
                
                infos_de_base.append({'Titre': titre, 'Prix': prix, 'Disponibilité': stock})
                tasks.append(recuperer_description_livre(session, href))


            descriptions = await asyncio.gather(*tasks)

            for idx, info in enumerate(infos_de_base):
                info['Description'] = descriptions[idx]
                page_data.append(info)
        else:
            print(f"Erreur sur la page {i} : {response.status}")
    
    return page_data

async def main():
    async with aiohttp.ClientSession() as session:

        tasks = [scrap_page(session, i) for i in range(1, 51)]

        results = await asyncio.gather(*tasks)

        listFinal = [item for sublist in results for item in sublist]
        

        df = pd.DataFrame(listFinal)
        
   
        livre_under20 = df[df['Prix'] < 20]
        print("\n--- Aperçu des livres < 20£ ---")
        print(livre_under20[['Titre', 'Prix']].head())

        # Sauvegarde        df.to_csv('resultats_livres.csv', index=False, sep=';', encoding='utf-8-sig')
        print(f"\nTerminé ! {len(df)} livres sauvegardés dans 'resultats_livres.csv'")

if __name__ == "__main__":
    asyncio.run(main())