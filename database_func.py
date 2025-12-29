import sqlite3,os,sys

class Database:
	def __init__(self,db_name:str):
		'''
		contains all the logic for the database including the instance of the manager class

		:param db_name: Name of the data base 
		:type db_name: str
		'''
		#directory location
		if getattr(sys, 'frozen', False):
			app_path = os.path.dirname(sys.executable)

		else:
			app_path = os.path.dirname(os.path.abspath(__file__))

		self.path =app_path
		db_path = os.path.join(self.path,db_name)
		
		#database creation
		self.conn = sqlite3.connect(db_path)
		self.cursor = self.conn.cursor()

		self.create_tables()

		self.inventory = Table(self.cursor,'inventory')
		self.transactions = Table(self.cursor,'transactions')
		self.montlyR = Table(self.cursor,'montly_reports')

		self.manager = Db_manager(self.cursor)

	def create_tables(self):
		'''
		creates the tables for the database, tnventory, transactions, montly_reports
		'''
		self.cursor.execute("""CREATE TABLE	IF NOT EXISTS inventory(
					product_id TEXT,
					model TEXT,
					part_name TEXT,
					quantity INTEGER,
					cost REAL,
					price REAL
					  )""")
		
		self.cursor.execute("""CREATE TABLE	IF NOT EXISTS transactions(
					date TEXT,
					product_id TEXT,
					quantity INTEGER,
					price REAL,
					type TEXT,
					transaction_id TEXT
					  )""")
		
		self.cursor.execute("""CREATE TABLE IF NOT EXISTS montly_reports(
					date TEXT,
					content TEXT
					  )""")
		
		self.conn.commit()

	def save(self):
		"""
		save the work done
		
		"""
		self.conn.commit()

class Table:
	def __init__(self,cursor,table_name:str):
		'''
		contains the logic for a table in the database, multiplke fetching options, and modify add or eliminate information in the table
		
		:param cursor: curso from sql3
		:param table_name: name of the table 
		:type table_name: str
		'''
		self.cursor = cursor
		self.name = table_name

	def add_entry(self,entry:tuple):
		"""
		add an entry to any table
		
		:param entry: change depending on the specific table is going
		:type entry: tuple
		"""
		self.cursor.execute(f"INSERT INTO {self.name} VALUES {str(entry)}")
		
	def delete_entry(self,**kwargs):
		"""
		delates an entry
		
		:param id: item id 
		"""
		for parameter, value in kwargs.items():
			column = f"{parameter} = ?"
			target = (value,)
			
		self.cursor.execute(f'DELETE FROM {self.name} WHERE {column}',target)

	def quantity(self, product_id:str, new_quantity:int):
		"""
		add or substract one existence of the product to the inventory
		
		:param product_id: id 
		:param new_quantity: new quantity
		:type type: int
		"""
		if self.name == 'inventory':
			self.cursor.execute(f"UPDATE {self.name} SET quantity = {new_quantity} WHERE product_id = '{product_id}'")

		else:
			print(f'this function does not apply to {self.name}.db')

	def modify(self, product_id:str, type:str, new_value:float):
		"""
		only for inventory.db
		type has to be 'cost' or 'price'
		"""
		if self.name == 'inventory':
			self.cursor.execute(f"UPDATE {self.name} SET {type} = {new_value} WHERE product_id = '{product_id}'")
		else:
			print(f'this function does not apply to {self.name}.db')

	def fetch_product(self, product_id:str)->tuple:
		'''
		fecth product based on a product id
		
		:param product_id: id of the product
		:type product_id: str
		:return:information of the product from the table
		:rtype: tuple
		'''
		self.cursor.execute(f"SELECT * FROM {self.name} WHERE product_id = '{product_id}'")
		item = self.cursor.fetchall()
		return item
	
	def fetch_parameter(self, **kwargs)->list:
		'''
		fetch information from a table with the given parameters
		
		:param kwargs: year, month, day, item id, model, part, type, quantity
		:return: a list of tuples containing the information of the matching entry on the table for the given parameters
		:rtype: list
		'''
		values = []
		parameters = []

		if kwargs:
			for parameter, value in kwargs.items():
				if parameter == 'year':
					parameters.append("strftime('%Y', date) = ?")
				elif parameter == 'month':
					parameters.append("strftime('%m', date) = ?")
				elif parameter == 'day':
					parameters.append("strftime('%d', date) = ?")
				else:	
					parameters.append(f"{parameter} = ?")
				values.append(value)

		self.cursor.execute(f"SELECT * FROM {self.name}"+" WHERE "+" AND ".join(parameters),tuple(values))

		items = self.cursor.fetchall()
		return items

	def fetch_all(self)->list:
			'''
			fetch the entire table 
			
			:param self: Description
			:return: a list of tuples
			:rtype: list
			'''
			self.cursor.execute(f"SELECT * FROM {self.name}")
			items = self.cursor.fetchall()
			return items
	
class Db_manager:
	def __init__(self,cursor):
		'''
		functionality specifally for reports
		
		:param cursor: cursor
		'''
		self.cursor = cursor

	def monthly_report_join(self, date:str)->list:
		'''
		join transaction and inventory table to fetch information more precisly
		
		:param date: date 
		:type date: str
		:return: a list of tuples with all the matching items
		:rtype: list
		'''

		self.cursor.execute(""" 
							SELECT 
					  			t.product_id,
					  			i.part_name,
					  			t.quantity,
					  			t.price,
								(i.cost * t.quantity) AS total_cost
							FROM transactions t JOIN inventory i ON t.product_id = i.product_id
					  		WHERE t.date LIKE ?""",(f'{date}%',))
		
		return self.cursor.fetchall()
	
	def dead_stock_fetch(self)->list:
		'''
		fetch all the items from transation table in the last tree months
		
		:return: a list of tuples with the matching items
		:rtype: list
		'''
		
		self.cursor.execute("""
							SELECT
					  			product_id,
					  			transaction_id,
					  			type
					  		FROM transactions
					  		WHERE date >= date('now', 'start of month', '-3 month')""")
		
		return self.cursor.fetchall()