from database_func import Database

class Product:
    def __init__(self, database:Database, product_id:str):
        """
        object that manage each individual rule for the product in inventory
        
        :param database: Database object
        :param product_id: id of the product
        """
        self.db = database
        self.id = product_id
        self.product = self.db.inventory.fetch_product(self.id)

    def modify_quantity(self,quantity:int)->str:
        
        new_quantity = self.product[3]+quantity

        if new_quantity < 0:
            return 'No hay suficientes existencias para realizar esta transaccion'
        
        else:
            self.db.inventory.quantity(self.id,new_quantity)
            self.db.save()
            return f'Item {self.id} ahora tiene {new_quantity} existencias'
        
    def modify(self,**kwargs)->str:

        for key, value in kwargs.items():
            if key == 'price': sp_key = 'precio'
            else: sp_key = 'costo'

            if value == 0:
                return f'Item no puede tener {sp_key}: 0'
            
            elif value < 0:
                return f'Item no puede tener {sp_key} negativo'
            
            else:
                self.db.inventory.modify(self.id,key,value)
        self.db.save()
        return f'Item {self.id} fue modificado exitosamente'    

    def delate(self)->str:
        self.db.inventory.delate_entry(self.id)
        self.db.save()
        return f'Item {self.id} fue eliminado correctamente'
    
    def new_product(self, id:str, model:str, part:str, quantity:int, cost:float, price:float):
        products = self.db.inventory.fetch_all()

        for item in products:
            if item[0] == id:
                return f'Item {id} ya existe'
            
        if quantity < 0:
            return 'Item no puede tener existencias negativas'
            
        if cost <= 0:
            return 'Costo tiene que ser mayor que 0'  
        elif price <= 0:
            return 'Precio tiene que ser mayor que 0'
        
        self.db.inventory.add_entry((id,model,part,quantity,cost,price))
        self.db.save()


class Report:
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
