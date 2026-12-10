################
## API
################

import os
import sqlite3
import pandas as pd
from flask import Flask, jsonify, request, abort

app = Flask(__name__)

bw_final_db = os.path.join("data", "bookworld_final.db")
token = "motdepasse"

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

@app.route("/sales-by-customer",methods=["GET"])
def sales_by_customer():
	conn = sqlite3.connect(bw_final_db)
	df = pd.read_sql("select * from sales_by_customer", conn)
	conn.close()

	return jsonify(df.to_dict(orient="records"))


if __name__ == "__main__":
	app.run(debug= True)	# True sur GitHub, passer en False en production (lorsqu'API sur serveur)
