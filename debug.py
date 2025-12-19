from database_func import *
import datetime

db = Database('debug_db')
year_ =2025
month_ =11

if datetime.date(year_,month_,1) < datetime.date.today().replace(day=1):
    print('check')
else:
    print('uncheck')