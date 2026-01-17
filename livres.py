import asyncio
import aiohttp
from bs4 import BeautifulSoup
import pandas as pd 


url = "http://books.toscrape.com/"
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}


def recuperer_description_livre(href_titre) :
    e_description = "no"
    url_detaille = "https://books.toscrape.com/catalogue/"+href_titre
    new_response = requests.get(url_detaille,headers = headers)
    new_response.encoding = new_response.apparent_encoding
    if new_response.status_code == 200 :
        html = new_response.text
        soup = BeautifulSoup(html, 'html5lib')
        e_description = soup.find("article",class_="product_page").find("p",class_ = None)
        if e_description == None :
            e_description = "pas de description"
            return e_description
        else : 
            return e_description.text

    else :
        print("ERREUR : ",response.status_code)



nombre_livre = 0
data_set=[]
print("----Demarrage----")
for i in range(1,51) :
    new_url = "https://books.toscrape.com/catalogue/page-"+str(i)+".html"
    response = requests.get(new_url,headers=headers)
    response.encoding = response.apparent_encoding
    if response.status_code == 200:
        html = response.text
        
        soup = BeautifulSoup(html, 'html5lib')
        e_livre = soup.find_all("article", class_ = "product_pod")
        nombre_livre += len(e_livre)
        print(f"--Page n°{i}-- ")
        print(f"nombre de livres trouvee = {nombre_livre}\n")
        liste_titres = []
        liste_prix =[]
        liste_stock =[]
        liste_description =[]
        
        
        for i in e_livre :
            titre_temp = i.find("h3").find("a").text
            liste_titres.append(titre_temp)
            
            
            prix_temp = i.find("p",class_="price_color").text.replace('£', '')
            prix_temp = float(prix_temp)
            liste_prix.append(prix_temp)
            

            stock_temp = i.find("p",class_="instock availability").text.strip()
            liste_stock.append(stock_temp)

            href_h3 = i.find("h3").find("a").get("href")
            description_temp = recuperer_description_livre(href_h3)
            liste_description.append(description_temp)
            

            data_set.append({
                'Titre': titre_temp,
                'Prix': prix_temp,
                'Disponibilité': stock_temp,
                'Description': description_temp
            })
    else:
        print("ERREUR : ",response.status_code)
    f = open("livre.html","w")
    f.write(html)
    f.close()
    
df = pd.DataFrame(data_set)


livre_under20 = df[df['Prix'] < 20]
print(livre_under20)
    
df.to_csv('/Users/malcolmblesa/Desktop/testWebSraping/resultats_livres.csv', index=False, encoding= response.apparent_encoding , sep = ';')
print("\n Données sauvegardées dans 'resultats_livres.csv'")


print("--------FIN--------")