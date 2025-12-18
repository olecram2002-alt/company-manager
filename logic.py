from database_func import Database
import uuid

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

    def modify_quantity(self,quantity:int)->tuple:
        new_quantity = self.product[0][3] + quantity

        if new_quantity < 0:
            return (False,'No hay suficientes existencias para realizar esta transaccion')
        
        else:
            self.db.inventory.quantity(self.id,new_quantity)
            self.db.save()
            return (True,'')
        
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

    def delete(self)->str:
        quantity = self.product[0][3]

        if quantity != 0:
            return 'No se puede eliminar un item si la existencia es mayor a cero'
        self.db.inventory.delete_entry(product_id=self.id)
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

class Transaction:
    def __init__(self, database:Database, product_id:str):
        self.db = database
        self.id = product_id
        self.m_tax = 0.11

    def new_transaction(self, quantity:int, date:str, type_:str)->str:
        item = Product(self.db,self.id)
        price = item.product[0][5]

        if '-' in type_:
            new_price = round(price-price*self.m_tax,2)
        else:
            new_price = price
        
        validate, message = item.modify_quantity(quantity)

        if not validate:
            return message
        
        transaction_id = str(uuid.uuid4())
        print(transaction_id)
        
        self.db.transactions.add_entry((date,self.id,abs(quantity),new_price,type_,transaction_id))
        self.db.save()
        return 'Transaccion agregada exitosamente'
            
    def delete(self, trans_id:str, quantity:int, type_:str)->str:
        if 'Venta' in type_:
            new_quantity = int(quantity)
        if 'Compra' in type_:
            new_quantity = -int(quantity)

        item = Product(self.db,self.id)

        item.modify_quantity(new_quantity)

        self.db.transactions.delete_entry(transaction_id=trans_id)
        self.db.save()

class Report:
    def __init__(self,database:Database):
        self.db = database

    