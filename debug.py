from database_func import *

db = Database('debug_db')

#db.inventory.add_entry(('#001','miata','engine',2,105.45,300.99))
#db.inventory.modify('#001','price',100.00)

db.transactions.add_entry((2025,7,0,'#001',1,'sell'))
db.transactions.add_entry((2025,7,0,'#001',1,'sell'))
db.transactions.add_entry((2025,7,0,'#001',1,'sell'))
db.save()

print(db.transactions.fetch_all())
