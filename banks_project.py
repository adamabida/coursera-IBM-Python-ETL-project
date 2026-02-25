# Code for ETL operations on Country-GDP data

# Importing the required libraries

import requests
from bs4 import BeautifulSoup
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime 

url ="https://web.archive.org/web/20230908091635 /https://en.wikipedia.org/wiki/List_of_largest_banks"
er ="https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBMSkillsNetwork-PY0221EN-Coursera/labs/v2/exchange_rate.csv"
table_attri_final=["Name","MC_USD_Billion" ,"MC_GBP_Billion","MC_EUR_Billion","MC_INR_Billion"]
output_path = r"C:\Users\adama\OneDrive\Documents\code\Projects\IBM\FinalProject\banks_project.csv"
db_name="Banks.db"
table_name="Largest_banks"
csv_path=r"C:\Users\adama\OneDrive\Documents\code\Projects\IBM\FinalProject\exchange_rate.csv"


table_attribs=["Name","MC_USD_Billion"]


def log_progress(message):
    timestamp_format='%Y-%h-%d-%H:%M:%S'
    now = datetime.now()
    timestamp = now.strftime(timestamp_format)
    with open(".\code_log.txt","a") as f :
        f.write(timestamp + ' : ' + message + '\n')

def extract(url, table_attribs):
    response = requests.get(url)
    soup = BeautifulSoup(response.text ,"html.parser" )
    df =pd.DataFrame(columns =table_attribs)

    tables = soup.find_all("tbody")
    market_cap=tables[0]
    cap_rows = market_cap.find_all("tr")
    for row in cap_rows:
        cap_col = row.find_all("td")
        if cap_col != []: 
            hyper =cap_col[1].find_all("a")
            if hyper is not None :
                mc =float(cap_col[2].text[:-1])  
                name = str(hyper[1].contents[0])
                dic={"Name":[name] ,"MC_USD_Billion": [mc] }
            df1= pd.DataFrame(dic)
            df= pd.concat([df,df1],ignore_index=True)
    df
    return df


def transform(df, csv_path):
    csv= pd.read_csv(csv_path)
    dic= csv.set_index('Currency').to_dict()['Rate']
    gbp_rate = float(dic['GBP'])
    df['MC_GBP_Billion'] = [np.round(x * gbp_rate, 2) for x in df['MC_USD_Billion']]
    gbp_rate = float(dic['EUR'])
    df['MC_EUR_Billion'] = [np.round(x * gbp_rate, 2) for x in df['MC_USD_Billion']]
    gbp_rate = float(dic['INR'])
    df['MC_INR_Billion'] = [np.round(x * gbp_rate, 2) for x in df['MC_USD_Billion']]

    return df

def load_to_csv(df, output_path):
    df.to_csv(output_path)

def load_to_db(df, sql_connection, table_name):
    df.to_sql(table_name,sql_connection,if_exists="replace",index=False)

def run_query(query_statement,sql_connection):
    print (pd.read_sql(query_statement,sql_connection))



df = extract(url,table_attribs)
log_progress("Data extraction complete. Initiating Transformation process")

print(df) #extracted data before transformation

df = transform(df,csv_path)
log_progress("Data transformation complete. Initiating Loading process")
print(df) #data after transformation,

load_to_csv(df,output_path)
log_progress('Data saved to CSV file')

sql_connection = sqlite3.connect("Banks.db")
log_progress('SQL Connection initiated')
load_to_db(df,sql_connection,table_name)
log_progress('Data loaded to Database as a table, Executing queries')
print('-------------------------------------------')
query1="SELECT * FROM Largest_banks"
query2="SELECT AVG(MC_GBP_Billion) FROM Largest_banks"
query3="SELECT Name from Largest_banks LIMIT 5"

run_query(query1,sql_connection)
log_progress("Process Complete")

run_query(query2,sql_connection)
log_progress("Process Complete")

run_query(query3,sql_connection)
log_progress("Process Complete")

sql_connection.close()
log_progress("Server Connection closed")
