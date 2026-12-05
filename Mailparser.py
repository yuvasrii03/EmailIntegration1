import json
import uuid
from bs4 import BeautifulSoup

#Parse html and print output as json
def parse_html_table(data):
    parse_html = BeautifulSoup(data,"html.parser")
    #Get headers
    header=[]

    for i in parse_html.find_all("th"):
        header.append(i.get_text(strip=True))

    #Get all rows and values in dicionary

    dictionary=[]

    for rows in parse_html.find_all("tr")[1:]:
        values=[]
        for cols in rows.find_all("td"):
            values.append(cols.get_text(strip=True))
        dictionary.append(dict(zip(header,values)))

    return dictionary

#Parse html and print output as json and save in a file
def parse_html_template(data):

    parse_html = BeautifulSoup(data,"html.parser")

    #Add /n if br tag present
    for i in parse_html.find_all("br"):
        i.replace_with("\n")

    #add : if not present

    for i in parse_html.find_all("tr"):
        c=i.find_all("td")
        if len(c) == 2:
            c[0].append(":")

    dictionary={}
    for rows in parse_html.get_text().splitlines():
        if ":" in rows:
            key,value = rows.split(":",1)
            if key.strip() and value.strip():
                dictionary[key.strip()] = value.strip()

    with open("jsonoutput.txt",'w')as f:
        json.dump(dictionary, f, indent=2)

    return dictionary,"jsonoutput.txt"

def parse_textfile(data):

    keyvalues={}
    parseddata=[]
    for i in data:
        line = i.strip()

        if not line or line.startswith("#") or "|" not in line:
            continue
        #Make header and assign each value
        parseddata.append({
            "Timestamp" : line.split("|")[0],
            "Status" : line.split("|")[1]
        })

        #SPLIT BY : AND MAKE AS EACH KEY VALUE PAIR
        key,value = line.split("|",1)

        if key.strip() and value.strip():
            keyvalues[key.strip()] = value.strip()
    print(keyvalues)
    return parseddata
