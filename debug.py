from database_func import *

db = Database('debug_db')

for i in range(50):

    db.inventory.add_entry((f'#0{i}','miata','engine',2,105.45,300.99))

db.save()

print(db.inventory.fetch_all())
