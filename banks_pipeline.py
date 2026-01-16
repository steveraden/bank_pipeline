import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import datetime as dt
import sqlite3

exchange_rates_path = "exchange_rate.csv"
data_url = "https://web.archive.org/web/20230908091635/https://en.wikipedia.org/wiki/List_of_largest_banks"
table_attributes = ["Name", "MC_USD_Billion"]
table_attributes_final = (
    "[Name, MC_USD_Billion, MC_GBP_Billion, MC_EUR_Billion, MC_INR_Billion]"
)
output_file = "Largest_banks_data.csv"
output_db = "Banks.db"
table_name = "Largest_banks"
log_file_name = "code_log.txt"


def log_progress(message):
    """This function logs the mentioned message of a given stage of the
    code execution to a log file. Function returns nothing"""
    time_stamp = str(dt.datetime.now())
    with open(log_file_name, "a") as log_file:
        log_file.write(f"{time_stamp} : {message}")


def extract(url, table_attribs):
    """This function aims to extract the required information from the website and save it to a data frame.
    The function returns the data frame for further processing."""
    page = requests.get(url)
    soup = BeautifulSoup(page.text, "html.parser")
    neighbor = soup.select_one("#By_market_capitalization")
    table = neighbor.find_parent("h2").find_next_sibling("table")
    df = pd.DataFrame(columns=table_attributes)
    for row in table.find("tbody").find_all("tr"):
        cells = row.find_all("td")
        if len(cells) == 3:
            name = cells[1].text.replace("\n", "")
            MC_USD_Billion = float(cells[2].text.replace("\n", ""))
            data = pd.DataFrame([{"Name": name, "MC_USD_Billion": MC_USD_Billion}])
            df = pd.concat([df, data])
    return df


def transform(df, csv_path):
    """This function accesses the CSV file for exchange rate
    information, and adds three columns to the data frame, each
    containing the transformed version of Market Cap column to
    respective currencies"""
    rates_df = pd.read_csv(csv_path)
    exchange_rate = rates_df.set_index("Currency").to_dict()["Rate"]
    df["MC_GBP_Billion"] = calculate_rate("GBP", exchange_rate, df)
    df["MC_EUR_Billion"] = calculate_rate("EUR", exchange_rate, df)
    df["MC_INR_Billion"] = calculate_rate("INR", exchange_rate, df)
    return df


def calculate_rate(currency, exchange_rate, df):
    return [np.round(x * exchange_rate[currency], 2) for x in df["MC_USD_Billion"]]


def load_to_csv(df, output_path):
    """This function saves the final data frame as a CSV file in
    the provided path. Function returns nothing."""
    df.to_csv(path_or_buf=output_path, index=False, header=True)


def load_to_db(df, sql_connection, table_name):
    """This function saves the final data frame to a database
    table with the provided name. Function returns nothing."""
    df.to_sql(name=table_name, con=sql_connection, if_exists="replace")


def run_query(query_statement, sql_connection):
    """This function runs the query on the database table and
    prints the output on the terminal. Function returns nothing."""
    cursor = sql_connection.cursor()
    cursor.execute(query_statement)
    rows = cursor.fetchall()
    for row in rows:
        print(row)


log_progress("Preliminaries complete. Initiating ETL process")
df = extract(data_url, table_attributes)

log_progress("Data extraction complete. Initiating Transformation process")
transform(df, exchange_rates_path)

log_progress("Data transformation complete. Writing to CSV")
load_to_csv(df, output_file)

log_progress("Data saved to CSV file. Loading  database")
conn = sqlite3.Connection(output_db)
log_progress("SQL Connection initiated")

load_to_db(df, conn, table_name)
log_progress("Data loaded to Database as a table, Executing queries")
q1 = "SELECT * FROM Largest_banks"
q2 = "SELECT AVG(MC_GBP_Billion) FROM Largest_banks"
q3 = "SELECT Name from Largest_banks LIMIT 5"

run_query(q1, conn)
run_query(q2, conn)
run_query(q3, conn)
log_progress("Process Complete")

conn.close()
log_progress("Server Connection closed")
