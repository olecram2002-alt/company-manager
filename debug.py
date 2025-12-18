from database_func import *
from datetime import date

db = Database('debug_db')

for i in range(50):
    db.inventory.add_entry((f'#{i}','mazda','engine',3,200,300))
for i in range(20):
    db.transactions.add_entry(('2025-12-17','#1',1,300,'Venta',f'#{i}'))

db.save()
