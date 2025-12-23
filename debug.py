from database_func import *
from logic import *
import csv, os, textwrap


db = Database('debug_db')
'''
with open('inventory_debug.csv','r',newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        item = Product(db,row['ï»¿id'])
        print(item.new_product(row['ï»¿id'], row['model'], row['part'], 50, float(row['cost']), float(row['price'])))
    db.save()
'''
'''
product_data = []
for item in db.inventory.fetch_all():
    for entry in os.listdir('Barcodes'):
        if (item[2]+'--'+item[1]+'.png') == entry:
            product_data.append({'name':entry, 'image':os.path.join('Barcodes',entry)})
'''



