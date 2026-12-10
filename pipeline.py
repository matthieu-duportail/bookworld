################
## PIPELINE
################


import os
import pandas as pd
import numpy as np
import sqlite3
import requests
from bs4 import BeautifulSoup

############# chemin d'accès au csv ##########################
def extract_csv(path_csv):
    try:
        df_csv = pd.read_csv(path_csv)

    except FileNotFoundError as e:
        raise ValueError("Fichier CSV introuvable") from e

    except pd.errors.EmptyDataError as e:
        raise ValueError("Fichier CSV vide") from e

    return df_csv



############# chemin d'accès à la base de données #############
def extract_db(path_db):
    if not os.path.exists(path_db):
        raise ValueError("Base de données introuvable")
    conn = None                                                                                         # démarre avec une variable vide pour éviter des plantages du code

    try : 
        conn = sqlite3.connect(path_db)
        df_db_chan = pd.read_sql("select * from channels", conn)
        df_db_coun = pd.read_sql("select * from countries", conn)
        df_db_cate = pd.read_sql("select * from category_rules", conn) 
    except sqlite3.OperationalError as e:
        raise ValueError("Lecture de la base impossible") from e
    finally:
        if conn is not None:                                                                            # si la db a changée conn, donc pas d'erreur, clore la connexion
            conn.close()
       
    return df_db_chan, df_db_coun, df_db_cate



############# web scraping du site de bookworld #############
def scraper_books(url_bw):
    #### scraping de la première page ####
    try : 
        reponse_page = requests.get(url_bw, timeout = 10)
        reponse_page.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise ValueError("Scraping impossible, page non récupérée") from e

    reponse_page.encoding = "utf-8"
    html_content = reponse_page.text
    soup_page = BeautifulSoup(html_content, "html.parser")

    books = []
    for book in soup_page.find_all("article", class_="product_pod"):
        books.append({
            "book_name" : book.find("h3").find("a")["title"],                          # titre dans la balise h3 puis a, élément title <h3> <a href="..." title="..."
            "link" : book.find("h3").find("a")["href"],                                # lien produit dans la balise h3 puis a, élément href <h3> <a href="..."
            "price" : book.find("p", class_="price_color").get_text(strip=True),       # prix après la balise <p class="price_color">
            "rating" : book.find("p", class_="star-rating")["class"][1],               # note en format texte, dans  <p class="star-rating la_note_en_texte">
            "availability": book.find("p", class_="instock").get_text(strip=True)      # statut stock après la balise <p class="instock availability">  le_statut_du_stock 
                })

    df_wsc_page = pd.DataFrame(books)
    if len(df_wsc_page) == 0 :                                                         # df vide
        raise ValueError("Extraction vide : la page a peut-être changé")


    #### scraping des fiches produit de chaque livre ####
    ## listes vierges ##
    product_title_list = []                      # titre produit
    product_upc_list = []                        # code produit
    product_type_list = []                       # type du produit, tous "Books"
    product_price_ht_list = []                   # prix (excl. tax) - en pounds
    product_price_ttc_list = []                  # prix (incl. tax) - en pounds
    product_tax_list = []                        # coût taxe - en pounds
    product_availability_list = []               # nb de produit affiché en stock
    product_review_list = []                     # nb d'avis
    product_category_list = []                   # categorie du livre

    ## liste des libellés attendus ##
    expected_labels = [
        "UPC",
        "Product Type",
        "Price (excl. tax)",
        "Price (incl. tax)",
        "Tax",
        "Availability",
        "Number of reviews"]

    for url_partielle in df_wsc_page["link"]:

        ## reconstruire le lien complet et chargement de la page produit ##
        url_product = url_bw + url_partielle                                    

        try : 
            response_product = requests.get(url_product, timeout = 10)
            response_product.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ValueError("Scraping impossible de la page produit, page non récupérée") from e

        response_product.encoding = "utf-8"
        html_content = response_product.text
        soup_product = BeautifulSoup(response_product.text, "html.parser")

        ## titre produit ##
        product_title = soup_product.find("ul", class_="breadcrumb").find_all("li")[-1].get_text(strip=True)
        product_title_list.append(product_title)

        ## boucle pour les couples th/td ##
        rows = soup_product.find("table", class_="table-striped").find_all("tr")
        if len(rows) != 7:
            raise ValueError(f"Nombre de libellés incorrect : {len(rows)} au lieu de 7 attendus")
        if [row.find("th").get_text(strip=True) for row in rows] != expected_labels:
            raise ValueError("Les libellés de la page produit ont été modifiés")
        
        for row in rows :
            libelle = row.find("th").get_text(strip=True)
            valeur = row.find("td").get_text(strip=True)

            if libelle == "UPC":                                                    # code produit - premier couple th/td - th n'est pas chargé, la page web ne devant pas supprimer cette balise
                product_upc_list.append(valeur if valeur else np.nan)               # Si la balise existe en extrait le texte, sinon insère NaN (valeur manquante). Vigilance si la fiche ne contient plus le libellé, décallage.
            elif libelle == "Product Type":                                         # type produit - deuxieme couple th/td - th n'est pas chargé, la page web ne devant pas supprimer cette balise
                product_type_list.append(valeur if valeur else np.nan)              # Si la balise existe en extrait le texte, sinon insère NaN (valeur manquante)
            elif libelle == "Price (excl. tax)":                                    # prix taxe excluse  - troisieme couple th/td - th n'est pas chargé, la page web ne devant pas supprimer cette balise
                product_price_ht_list.append(valeur if valeur else np.nan)
            elif libelle == "Price (incl. tax)":                                    # prix taxe incluse
                product_price_ttc_list.append(valeur if valeur else np.nan)
            elif libelle == "Tax":                                                  # taxe
                product_tax_list.append(valeur if valeur else np.nan)
            elif libelle == "Availability":                                         # disponibilité du stock
                product_availability_list.append(valeur if valeur else np.nan)
            elif libelle == "Number of reviews":                                    # nb d'avis
                product_review_list.append(valeur if valeur else np.nan)
            else : 
                raise ValueError("La page produit a été modifiée, extraction des informations impossible")      # en cas de désaccord entre l'intitulé du libellé et l'ordre attendu

        ## categorie produit ##
        product_category = soup_product.find("ul", class_="breadcrumb").find_all("li")[2].get_text(strip=True)
        product_category_list.append(product_category)


    ## assemblage de toutes les listes dans un dictionnaire ##
    df_wsc_details = {                                                        
            'product_title': product_title_list,
            'product_code': product_upc_list,
            'product_type': product_type_list,
            'product_price_ht': product_price_ht_list,
            'product_price_ttc': product_price_ttc_list,
            'product_tax': product_tax_list,
            'product_availability': product_availability_list,
            'product_review': product_review_list,
            'product_category': product_category_list,
            }

    ## transformation du dictionnaire en df pandas ##
    df_wsc_details = pd.DataFrame(df_wsc_details)      

    return df_wsc_page, df_wsc_details

############# requête API taux de change ##########################
def api_exchrate(df_csv):
    date_min = df_csv["order_date"].min()
    date_max = df_csv["order_date"].max()
    url_exchange_rate_period = (f"https://api.frankfurter.dev/v2/rates?from={date_min}&to={date_max}&base=gbp&quotes=eur")

    try : 
        response_rate_period = requests.get(url_exchange_rate_period, timeout = 10)         # envoi une requête au serveur du site pour récupérer le contenu de la page HTML + sécurité temps maxi
        response_rate_period.raise_for_status()                                             # lève une erreur si 404, 500...
        data_rate_period = response_rate_period.json()

        exchange_rate_date = [item["date"] for item in data_rate_period]                    # parcours chaque clé"date" dans la base et l'attribut dans la liste exchange_rate_date
        exchange_rate_value = [item["rate"] for item in data_rate_period]                   # parcours chaque clé"rate" (le taux) dans la base et l'attribut dans la liste exchange_rate_value
        
        if any(rate <= 0 for rate in exchange_rate_value) :                                 # contrôle que toutes les valeurs contenues dans exchange_rate_value soient cohérentes
            raise ValueError("Taux de change invalide")

    except requests.exceptions.RequestException as e:
            raise ValueError("Requête API pour trouver la paire pounds/euros n'aboutit pas, informations non récupérées") from e
    except KeyError as e:
            raise ValueError("Clés \"rate\" ou \"date\"  absentes de la réponse API") from e


    df_api_exchrate = pd.DataFrame({
        "date": exchange_rate_date,
        "exchange_rate": exchange_rate_value
                        })

    return df_api_exchrate



############# nettoyage #############
def build_clean (df_csv, df_db_chan, df_db_coun, df_db_cate,df_wsc_page, df_wsc_details, df_api_exchrate):
    ## CSV ##
    df_csv_clean = df_csv.copy()
    df_csv_clean["order_date"] = pd.to_datetime(df_csv_clean["order_date"])
    df_csv_clean["customer_id"] = (df_csv_clean.groupby(["customer_first_name", "customer_last_name"]).ngroup() + 1)
    df_csv_clean["customer_id"] = "CLIENT_" + df_csv_clean["customer_id"].astype(str)
    df_csv_clean = df_csv_clean.drop(columns=["customer_first_name", "customer_last_name"], errors="ignore")              # suppression des colonnes comportant des données personnelles

    ## DB ##
    df_db_chan_clean = df_db_chan.copy()
    df_db_coun_clean = df_db_coun.copy()
    df_db_cate_clean = df_db_cate.copy()
    df_db_chan_clean.rename(columns={"is_active": "active_channel"}, inplace=True)
    nl = pd.DataFrame([{"country_code": "NL", "country_name": "Netherlands", "currency_code" : "EUR", "vat_rate" : 21.0, "region" : "Europe","is_active" : 1}])
    df_db_coun_clean = pd.concat([df_db_coun_clean, nl], ignore_index=True)
    df_db_coun_clean.rename(columns={"is_active": "active_country"}, inplace=True)

    ## SCRAPING ##
    df_wsc_page["book_name_norm"] = (df_wsc_page["book_name"].str.strip().str.casefold())
    df_wsc_details["book_name_norm"] = (df_wsc_details["product_title"].str.strip().str.casefold())
    if (df_wsc_page["book_name_norm"] == df_wsc_details["book_name_norm"]).all():
        df_wsc_clean = pd.concat([df_wsc_page.reset_index(drop=True),df_wsc_details.reset_index(drop=True)],axis=1)
    else:
        raise ValueError("Les titres des deux scrapings ne correspondent pas.")
    df_wsc_clean.drop(columns=["book_name_norm", "product_title"],inplace=True)
    df_wsc_clean.drop(columns=["link"],inplace=True)
    df_wsc_clean.drop(columns=["price"],inplace=True)

    df_wsc_clean["product_price_ht"] = df_wsc_clean["product_price_ht"].str.replace("£", "", regex=False).astype(float)
    df_wsc_clean["product_price_ttc"] = df_wsc_clean["product_price_ttc"].str.replace("£", "", regex=False).astype(float)
    df_wsc_clean = df_wsc_clean.rename(columns={
        "product_price_ht": "price_gbp_ht",
        "product_price_ttc": "price_gbp_ttc"})
    dict_rating = {"One" : 1, "Two" : 2, "Three" : 3, "Four" : 4, "Five" : 5}
    df_wsc_clean["rating"] = df_wsc_clean["rating"].map(dict_rating)
    if df_wsc_clean["rating"].isna().any():
        raise ValueError("Note inconnue : valeur absente de dict_rating")
    df_wsc_clean.drop(columns=["product_type"],inplace=True)
    df_wsc_clean["product_tax"] = df_wsc_clean["product_tax"].str.replace("£", "", regex=False).astype(float)
    df_wsc_clean["product_tax_rate"] = (df_wsc_clean["product_tax"] / df_wsc_clean["price_gbp_ht"] * 100)
    df_wsc_clean["product_stock"] = (df_wsc_clean["product_availability"].str.extract(r"\((\d+) available\)").astype("Int64"))
    df_wsc_clean.drop(columns=["product_availability"],inplace=True)
    df_wsc_clean.drop(columns=["product_review"],inplace=True)

    ## API ##
    df_api_exchrate_clean = df_api_exchrate.copy()
    df_api_exchrate_clean["date"] = pd.to_datetime(df_api_exchrate_clean["date"])
    df_api_exchrate_clean["exchange_rate"] = df_api_exchrate_clean["exchange_rate"].astype(float)

    return df_csv_clean, df_db_chan_clean, df_db_coun_clean, df_db_cate_clean, df_wsc_clean, df_api_exchrate_clean



def build_enrich (df_csv_clean, df_db_chan_clean, df_db_coun_clean, df_wsc_clean, df_api_exchrate_clean) :
    df_temp_merged = df_csv_clean.merge(df_db_chan_clean,on="channel_code",how="left")
    df_temp_merged = df_temp_merged.merge(df_db_coun_clean,on="country_code",how="left")
    df_temp_merged = df_temp_merged.merge(df_wsc_clean,on="book_name",how="left")
    df_merged = df_temp_merged.merge(df_api_exchrate_clean,left_on="order_date",right_on="date",how="left")
    df_merged.drop(columns=["date"], inplace=True)

    df_db_coun_vat = pd.DataFrame({
        "country_code":  ["FR", "BE", "DE", "ES", "IT", "PT", "GB", "IE", "NL", "US", "CA"],
        "book_vat_rate": [ 5.5,  6.0,  7.0,  4.0,  4.0,  6.0,  0.0,  0.0,  9.0, None, None],
        "vat_source": ["BOFiP", "Finances Belgique", "UStG - Annexe 2", "Agencia Tributaria", "Agenzia delle Entrate", "Código do IVA - Article 18", "HMRC - VAT Notice 701/10", "Revenue - Printed matter", "Belastingdienst", "Variable selon les États","Canada Revenue Agency"]})

    df_temp_enriched = df_merged.copy() 

    df_temp_enriched["price_eur_ht"] = df_temp_enriched["price_gbp_ht"] * df_temp_enriched["exchange_rate"]

    df_temp_enriched["revenue_gbp_gross"] = df_temp_enriched["quantity"] * df_temp_enriched["price_gbp_ht"]
    df_temp_enriched["revenue_eur_gross"] = df_temp_enriched["revenue_gbp_gross"] * df_temp_enriched["exchange_rate"]
    df_temp_enriched["discount_gbp"] = df_temp_enriched["revenue_gbp_gross"] * df_temp_enriched["discount_rate"]
    df_temp_enriched["discount_eur"] = df_temp_enriched["discount_gbp"] * df_temp_enriched["exchange_rate"]
    df_temp_enriched["revenue_gbp"] = df_temp_enriched["revenue_gbp_gross"] - df_temp_enriched["discount_gbp"]
    df_temp_enriched["revenue_eur"] = df_temp_enriched["revenue_gbp"] * df_temp_enriched["exchange_rate"]
    df_temp_enriched["acquisition_cost_eur"] = (df_temp_enriched["acquisition_cost_gbp"] * df_temp_enriched["exchange_rate"])
    df_enriched = df_temp_enriched.copy()

    return df_enriched, df_db_coun_vat



def build_agr (df_enriched):
    df_aggregated = df_enriched.copy()
    df_aggregated["order_month"] = df_aggregated["order_date"].dt.to_period("M")
    sales_by_month = df_aggregated.groupby("order_month").agg(
        total_orders=("order_id", "nunique"),
        total_customers=("customer_id", "nunique"),
        total_quantity_sold=("quantity", "sum"),
        revenue_gbp=("revenue_gbp", "sum"),
        revenue_eur=("revenue_eur", "sum"),
        discount_eur=("discount_eur", "sum")
                ).reset_index()
    sales_by_channel = df_aggregated.groupby([ "channel_name", "channel_group"]).agg(
        total_orders=("order_id", "nunique"),
        total_quantity_sold=("quantity", "sum"),
        revenue_eur=("revenue_eur", "sum"),
        acquisition_cost_eur=("acquisition_cost_eur", "sum")
                ).reset_index().sort_values(by="acquisition_cost_eur", ascending=False)

    sales_by_country = df_aggregated.groupby(["country_code", "country_name"]).agg(
        total_orders=("order_id","nunique"),
        total_quantity=("quantity","sum"),
        total_revenue_gbp=("revenue_gbp","sum"),
        total_revenue_eur=("revenue_eur","sum")
                ).reset_index()
    sales_by_country[["total_revenue_gbp", "total_revenue_eur"]] = sales_by_country[["total_revenue_gbp", "total_revenue_eur"]].round(2)

    sales_by_product_category_month = df_aggregated.groupby(["product_category", "order_month"]).agg(
        total_orders=("order_id", "nunique"),
        total_quantity_sold=("quantity", "sum"),
        revenue_eur=("revenue_eur", "sum")
                ).reset_index()

    sales_by_book = df_aggregated.groupby("book_name").agg(
        total_orders=("order_id", "nunique"),
        total_quantity_sold=("quantity", "sum"),
        revenue_eur=("revenue_eur", "sum")
                ).reset_index().sort_values(by="revenue_eur", ascending=False)

    sales_by_customer = df_aggregated.groupby("customer_id").agg(
        total_orders=("order_id", "nunique"),
        total_quantity_sold=("quantity", "sum"),
        revenue_eur=("revenue_eur", "sum"),
        discount_eur=("discount_eur", "sum")
                ).reset_index()
    sales_by_customer["average_order_value_eur"] = (sales_by_customer["revenue_eur"] / sales_by_customer["total_orders"]).round(2)
    sales_by_customer = sales_by_customer.sort_values(by="revenue_eur", ascending=False)

    return sales_by_month, sales_by_channel, sales_by_country, sales_by_product_category_month, sales_by_book, sales_by_customer


def create_final_db (final_db, df_csv_clean, df_wsc_clean, df_db_chan_clean, df_db_coun_clean, df_api_exchrate_clean, df_db_coun_vat, sales_by_month, sales_by_country, sales_by_product_category_month, sales_by_channel, sales_by_book, sales_by_customer):
    
    ## suppression de la base existante si elle existe ##
    if os.path.exists(final_db):
        try:
            os.remove(final_db)
        except PermissionError:
            raise PermissionError("Impossible de supprimer la base : vérifie qu'elle n'est pas ouverte dans un autre logiciel.")
    
    conn = None

    try :
        conn = sqlite3.connect(final_db)
        conn.execute("PRAGMA foreign_keys = ON")

        with open("schema_final.sql", encoding="utf-8") as f:
            conn.executescript(f.read())

            # tables dimensionnelles - ordre nécessaire pour la FK
            df_wsc_clean.to_sql("books", conn, if_exists="append", index=False)
            df_db_chan_clean.to_sql("channels", conn, if_exists="append", index=False)
            df_db_coun_clean.to_sql("countries", conn, if_exists="append", index=False)
            df_api_exchrate_clean.to_sql("exchange_rate", conn, if_exists="append", index=False)

            # table factuelle - ordre nécessaire pour la FK
            df_csv_clean.to_sql("sales", conn, if_exists="append", index=False)
        
            # tables d'agrégation
            # conversion des périodes mensuelles en chaînes de caractères pour SQLite
            sales_by_month["order_month"] = sales_by_month["order_month"].astype(str)
            sales_by_product_category_month["order_month"] = sales_by_product_category_month["order_month"].astype(str)

            sales_by_month.to_sql("sales_by_month", conn, if_exists="append", index=False)
            sales_by_channel.to_sql("sales_by_channel", conn, if_exists="append", index=False)
            sales_by_country.to_sql("sales_by_country", conn, if_exists="append", index=False)
            sales_by_product_category_month.to_sql("sales_by_product_category_month", conn, if_exists="append", index=False)
            sales_by_book.to_sql("sales_by_book", conn, if_exists="append", index=False)
            sales_by_customer.to_sql("sales_by_customer", conn, if_exists="append", index=False)

            # table des taux réduits
            df_db_coun_vat.to_sql("vat_tax_reduced", conn, if_exists="append", index=False)
    
        conn.commit()
    except sqlite3.Error as e:
        conn.rollback()
        raise ValueError("Écriture dans la base finale impossible") from e
    finally:
        if conn is not None:
            conn.close()                                                        

    return




if __name__ == "__main__":

    raw_data = "raw_data"
    raw_csv = os.path.join(raw_data, "base_de_donnees_bookworld.csv")         # fichier à fournir, assemble les deux parties du path vers le fichier / pour Windows, \ pour mac
    raw_db = os.path.join(raw_data, "bookworld_reference.db")
    url_bw =  "https://books.toscrape.com/"

    processed_data = "processed_data"
    os.makedirs(processed_data, exist_ok=True)
    final_db = os.path.join(processed_data, "bookworld_final.db")


    df_csv = extract_csv(raw_csv)
    print(df_csv.shape)                                                            # (240, 10) attendu
    
    df_db_chan, df_db_coun, df_db_cate = extract_db (raw_db)
    print(df_db_chan.shape, df_db_coun.shape, df_db_cate.shape)                    # (4, 5) (10, 6) (10, 5) attendus
    
    df_wsc_page, df_wsc_details = scraper_books(url_bw)
    print(df_wsc_page.shape, df_wsc_details.shape)                                 # (20, 5) (20, 9) attendus

    df_api_exchrate = api_exchrate(df_csv)
    print(df_api_exchrate.shape)                                                   # (178,2) attendu 178 étant la période des ventes en jours
    print("extraction and scraping completed")

    df_csv_clean, df_db_chan_clean, df_db_coun_clean, df_db_cate_clean, df_wsc_clean, df_api_exchrate_clean = build_clean (df_csv, df_db_chan, df_db_coun, df_db_cate,df_wsc_page, df_wsc_details, df_api_exchrate)
    print("cleaning completed")
    
    df_enriched, df_db_coun_vat = build_enrich (df_csv_clean, df_db_chan_clean, df_db_coun_clean, df_wsc_clean, df_api_exchrate_clean)
    print("enrichment completed")

    sales_by_month, sales_by_channel, sales_by_country, sales_by_product_category_month, sales_by_book, sales_by_customer = build_agr (df_enriched)
    print("aggregation completed")

    create_final_db (final_db, df_csv_clean, df_wsc_clean, df_db_chan_clean, df_db_coun_clean, df_api_exchrate_clean, df_db_coun_vat, sales_by_month, sales_by_country, sales_by_product_category_month, sales_by_channel, sales_by_book, sales_by_customer)
    print("database creation completed")

    print("pipeline completed successfully")



