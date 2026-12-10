
------------------------------------------------------
-- bookworld_final_db --
-- tables de la base --


------------------------------------------------------
-- destruction des tables avant création --
-- ordre de suppression contraint par les FK --

DROP TABLE IF EXISTS "sales";
DROP TABLE IF EXISTS "vat_tax_reduced";

DROP TABLE IF EXISTS "sales_by_month";
DROP TABLE IF EXISTS "sales_by_channel";
DROP TABLE IF EXISTS "sales_by_country";
DROP TABLE IF EXISTS "sales_by_product_category_month";
DROP TABLE IF EXISTS "sales_by_book";
DROP TABLE IF EXISTS "sales_by_customer";

DROP TABLE IF EXISTS "countries";
DROP TABLE IF EXISTS "channels";
DROP TABLE IF EXISTS "books";
DROP TABLE IF EXISTS "exchange_rate";



------------------------------------------------------
-- tables dimensionnelles --

CREATE TABLE "countries" (
	"country_code" TEXT NOT NULL,
	"country_name" TEXT NOT NULL,
	"currency_code" TEXT NOT NULL,
	"vat_rate" REAL NOT NULL,
	"region" TEXT NOT NULL,
	"active_country" INTEGER NOT NULL,
	PRIMARY KEY("country_code")
);

CREATE TABLE "channels" (
	"channel_code" TEXT NOT NULL UNIQUE,
	"channel_name" TEXT NOT NULL,
	"acquisition_cost_gbp" REAL NOT NULL,
	"channel_group" TEXT NOT NULL,
	"active_channel" INTEGER NOT NULL,
	PRIMARY KEY("channel_code")
);

CREATE TABLE "books" (
	"book_name" TEXT NOT NULL,
	"rating" INTEGER NOT NULL,
	"availability" TEXT NOT NULL,
	"product_code" TEXT NOT NULL,
	"price_gbp_ht" REAL NOT NULL,
	"price_gbp_ttc" REAL NOT NULL,
	"product_tax" REAL NOT NULL,
	"product_category" TEXT NOT NULL,
	"product_tax_rate" REAL NOT NULL,
	"product_stock" INTEGER NOT NULL,
	PRIMARY KEY("book_name")
);

CREATE TABLE "exchange_rate" (
	"date" DATE NOT NULL,
	"exchange_rate" REAL NOT NULL,
	PRIMARY KEY("date")
);

CREATE TABLE "vat_tax_reduced" (
	"country_code" TEXT NOT NULL,
	"book_vat_rate" REAL,
	"vat_source" TEXT NOT NULL,
	PRIMARY KEY("country_code"),
	FOREIGN KEY ("country_code") REFERENCES "countries"("country_code")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

------------------------------------------------------
-- table factuelle --

CREATE TABLE "sales" (
	"order_id" TEXT NOT NULL,
	"order_date" DATE NOT NULL,
	"book_id" TEXT NOT NULL,
	"country_code" TEXT NOT NULL,
	"channel_code" TEXT NOT NULL,
	"quantity" INTEGER NOT NULL,
	"discount_rate" REAL NOT NULL,
	"book_name" TEXT NOT NULL,
	"customer_id" TEXT NOT NULL,
	PRIMARY KEY("order_id"),
	FOREIGN KEY ("country_code") REFERENCES "countries"("country_code")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("channel_code") REFERENCES "channels"("channel_code")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("book_name") REFERENCES "books"("book_name")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("order_date") REFERENCES "exchange_rate"("date")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);


------------------------------------------------------
-- tables d'agrégation

CREATE TABLE "sales_by_month" (
	"order_month" TEXT NOT NULL,
	"total_orders" INTEGER NOT NULL,
	"total_customers" INTEGER NOT NULL,
	"total_quantity_sold" INTEGER NOT NULL,
	"revenue_gbp" REAL NOT NULL,
	"revenue_eur" REAL NOT NULL,
	"discount_eur" REAL NOT NULL,
	PRIMARY KEY("order_month")
);

CREATE TABLE "sales_by_channel" (
	"channel_name" TEXT NOT NULL,
	"channel_group" TEXT NOT NULL,
	"total_orders" INTEGER NOT NULL,
	"total_quantity_sold" INTEGER NOT NULL,
	"revenue_eur" REAL NOT NULL,
	"acquisition_cost_eur" REAL NOT NULL,
	PRIMARY KEY("channel_name", "channel_group")
);

CREATE TABLE "sales_by_country" (
	"country_code" TEXT NOT NULL,
	"country_name" TEXT NOT NULL,
	"total_orders" INTEGER NOT NULL,
	"total_quantity" INTEGER NOT NULL,
	"total_revenue_gbp" REAL NOT NULL,
	"total_revenue_eur" REAL NOT NULL,
	PRIMARY KEY("country_code")
);

CREATE TABLE "sales_by_product_category_month" (
	"product_category" TEXT NOT NULL,
	"order_month" TEXT NOT NULL,
	"total_orders" INTEGER NOT NULL,
	"total_quantity_sold" INTEGER NOT NULL,
	"revenue_eur" REAL NOT NULL,
	PRIMARY KEY("product_category", "order_month")
);

CREATE TABLE "sales_by_book" (
	"book_name" TEXT NOT NULL,
	"total_orders" INTEGER NOT NULL,
	"total_quantity_sold" INTEGER NOT NULL,
	"revenue_eur" REAL NOT NULL,
	PRIMARY KEY("book_name")
);

CREATE TABLE "sales_by_customer" (
	"customer_id" TEXT NOT NULL,
	"total_orders" INTEGER NOT NULL,
	"total_quantity_sold" INTEGER NOT NULL,
	"revenue_eur" REAL NOT NULL,
	"discount_eur" REAL NOT NULL,
	"average_order_value_eur" REAL NOT NULL,
	PRIMARY KEY("customer_id")
);
