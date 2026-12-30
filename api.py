################
## API
################

import os
import sqlite3
import pandas as pd
from flask import Flask, jsonify, request, abort
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
bw_final_db = os.path.join("processed_data", "bookworld_final.db")
token = os.getenv("bookworld_api_token")

if not token:
	raise RuntimeError("La variable bookworld_api_token n'est pas définie dans l'environnement, accès bloqué.")

# endpoint contrôle par mot de passe
@app.before_request
def check_key():
	if request.path == "/health":
		return
	if request.headers.get("x-token") != token:
		abort(401)

# endpoint contrôle de l'api rest
@app.route("/health", methods=["GET"])
def health():
	return jsonify({"status":"ok"})


# endpoints des tables d'agrégation
@app.route("/sales-by-month",methods=["GET"])
def sales_by_month():
	conn = sqlite3.connect(bw_final_db)
	df = pd.read_sql("select * from sales_by_month", conn)
	conn.close()

	return jsonify(df.to_dict(orient="records"))


@app.route("/sales-by-channel",methods=["GET"])
def sales_by_channel():
	conn = sqlite3.connect(bw_final_db)
	df = pd.read_sql("select * from sales_by_channel", conn)
	conn.close()

	return jsonify(df.to_dict(orient="records"))


@app.route("/sales-by-country",methods=["GET"])
def sales_by_country():
	conn = sqlite3.connect(bw_final_db)
	df = pd.read_sql("select * from sales_by_country", conn)
	conn.close()

	return jsonify(df.to_dict(orient="records"))


@app.route("/sales-by-product-category-month",methods=["GET"])
def sales_by_product_category_month():
	conn = sqlite3.connect(bw_final_db)
	df = pd.read_sql("select * from sales_by_product_category_month", conn)
	conn.close()

	return jsonify(df.to_dict(orient="records"))


@app.route("/sales-by-book",methods=["GET"])
def sales_by_book():
	conn = sqlite3.connect(bw_final_db)
	df = pd.read_sql("select * from sales_by_book", conn)
	conn.close()

	return jsonify(df.to_dict(orient="records"))



if __name__ == "__main__":
	app.run(debug= False)	# False sur GitHub et  production pour ne pas exposer une debogueur interactif (même local) 
