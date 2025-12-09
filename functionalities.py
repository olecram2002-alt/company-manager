from database_func import *

class Manager:
    def __init__(self):
        self.db = Database('main_db')

        self.report = Report_creator(self.db)

class Report_creator:
    def __init__(self,database:Database):
        self.db = database

    def month_stats(self,month_:int, year_:int):
        transactions = self.db.transactions.fetch_parameter(month=month_,year=year_)
        inventory = self.db.inventory.fetch_all()
        gross_sales = 0 
        expenses = 0
        net_sales = 0
        salaries = {}
        inventory_value = 0

        for transaction in transactions:
            product_id = transaction[3]

            if transaction[5] == 'sell':
                _,_,_,_,cost,price = self.db.inventory.fetch_product(product_id)
                gross_sales += price
                net_sales += price - cost

            elif transaction[5] == 'buy':
                _,_,_,_,cost,price = self.db.inventory.fetch_product(product_id)
                expenses += cost


        for entry in inventory:
            inventory_value += round(entry[3]*entry[4],2)
        
#change salaries here in future adjustments

        salaries['marcelo'] = round(net_sales*0.35,2)
        salaries['carlos'] = salaries['marcelo']
        salaries['antonio'] = round(net_sales-2*salaries['marcelo'],2)

        expenses += salaries['marcelo'] + salaries['antonio'] +salaries['carlos']

        revenue = gross_sales - expenses

        self.db.montlyR.add_entry((year_,month_,gross_sales,expenses,net_sales,revenue,inventory_value))

        return gross_sales, expenses, net_sales, salaries, inventory_value, revenue


