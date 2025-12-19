from database_func import *
import csv

db = Database('debug_db')

with open('inventory_debug.csv','r',newline='') as f:
    reader = csv.DictReader(f)
    for row in reader:
        db.inventory.add_entry((row['ï»¿id'], row['model'], row['part'], 50, row['cost'], row['price']))
    db.save()
