from database_func import *

class Manager:
    def __init__(self):
        self.db = Database('main_db')

        self.report = Report_creator(self.db)

class Report_creator:
    def __init__(self,database:Database):
        self.db = database

    def month_stats(self,month_:int, year_:int)->tuple:
        """
        generates report for the month including gross sales revenue and inventory value,
        upload report into database for future reference
        
        :type month_: int
        :type year_: int
        """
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
        self.db.save()

        return gross_sales, expenses, net_sales, salaries, inventory_value, revenue
    
    def flash_report(self,**kwargs)->tuple:
        """
        generate a sales report for the specified range

        :param kwargs: year, month, week or just 'all'
        """
        if kwargs == 'all':
            transactions = self.db.transactions.fetch_all()
        else:
            transactions = self.db.transactions.fetch_parameter(kwargs)

        sales = 0
        expenses = 0

        for item in transactions:
            if item[5] == 'sell':
                item_info = self.db.inventory.fetch_product(item[3])
                sales += item_info[5]
            elif item[5] == 'buy':
                item_info = self.db.inventory.fetch_product(item[3])
                expenses += item_info[4]

        #top 3
        item_ids = {item[3] for item in transactions}
        item_dict = {}

        for id in item_ids:
            item_dict[id] = 0 

        for id in item_ids:
            for item in transactions:
                if item[3] == id and item[5] == 'sell': 
                    item_dict[id] += item[4]

        sorted_dicted = dict(sorted(item_dict.items(),key=lambda item: item[1], reverse=True))

        return sales, expenses, sorted_dicted