from database_func import Database
import uuid, datetime, barcode, os, textwrap
from barcode.writer import ImageWriter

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

        code = Barcode(self.db, self.id, self.product[0][2], self.product[0][1])
        message = code.delete_barcode()

        return (f'Item {self.id} fue eliminado' + ',' + message)
    
    def new_product(self, id:str, model:str, part:str, quantity:int, cost:float, price:float)->str:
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

        code = Barcode(self.db, self.id, part, model)
        message = code.Get_barcode()

        return (f'item {self.id} fue creado' + ',' + message)

class Transaction:
    def __init__(self, database:Database, product_id:str):
        self.db = database
        self.id = product_id
        self.m_tax = 0.11

    def new_transaction(self, quantity:int, date:str, type_:str)->str:
        item = Product(self.db,self.id)
        price = item.product[0][5]

        if '-' in type_:
            new_price = round((price-price*self.m_tax)*abs(quantity),2)
        else:
            new_price = price*abs(quantity)
        
        validate, message = item.modify_quantity(quantity)

        if not validate:
            return message
        
        transaction_id = str(uuid.uuid4())
        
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

        return 'Transacion eliminada'

class Report:
    def __init__(self,database:Database):
        self.db = database

    def monthly_report(self,date:str)->str:
        #report existence check
        
        reports = self.db.montlyR.fetch_all()
        if reports:
            for date_, text in reports:
                if date_ == date:
                    formated_text = text.replace('\\n','\n')
                    return formated_text, 'Reporte emitido desde la base de datos'

        #pre report 
        year_,month_ = date.split('-')

        transaction_data = self.db.manager.monthly_report_join(date)
        inventory_data = self.db.inventory.fetch_all()

        if len(transaction_data) < 1:
            return f'No hay ninguna transaccion para el {month_} del {year_} \nno se puede hacer un reporte'
        
        category_dict = {}
        
        #monthly data
        gross_revenue = 0
        cogs = 0

        for product_id, part_name, quantity, total_price, total_cost in transaction_data:

            gross_revenue += total_price
            cogs += total_cost

            #top 3/botom 3 cat
            if part_name in category_dict:
                category_dict[part_name] += quantity
            else:
                category_dict[part_name] = quantity

        gross_profit = gross_revenue - cogs

        gross_marging = (gross_profit / gross_revenue)*100

        #payout
        marcelo = gross_profit*0.35
        carlos = gross_profit*0.35
        antonio = gross_profit*0.30

        payroll_profit_marging = ((gross_profit - marcelo - carlos - antonio) / gross_profit)*100

        #inventory data
        inventory_value = 0


        for item in inventory_data:
            inventory_value += item[3]*item[4]


        stock_sell_ratio = inventory_value / gross_revenue

        #sells insides
        sell_avg = gross_revenue / len(transaction_data)

        sorted_category = sorted(category_dict.items(), key=lambda item: item[1], reverse=True)

        top3 = [f'{item[0]:>60}' for item in sorted_category[:3]]
        top3_text = '\n'.join(top3)

        report = (
            f'{'Datos del mes'.center(60)}\n'
            f'{'='*60}\n\n'
            f'{'Ganancia Bruta':-<45}${gross_revenue:>15,.2f}\n'
            f'{'Costo total de bines':-<45}${cogs:>15,.2f}\n'
            f'{'Ganancia neta':-<45}${gross_profit:>15,.2f}\n\n'
            f'{'Margen de ganancia':-<45}%{gross_marging:>15,.0f}\n\n'
            f'{'-'*60}\n\n'
            f'{'Sueldo'.center(60)}\n'
            f'{'='*60}\n\n'
            f'{'Marcelo':-<45}${marcelo:>15,.2f}\n'
            f'{'Carlos':-<45}${carlos:>15,.2f}\n'
            f'{'Antonio':-<45}${antonio:>15,.2f}\n\n'
            f'{'Margen de ganancia':-<45}%{payroll_profit_marging:>15,.0f}\n\n'
            f'{'-'*60}\n\n'
            f'{'Inventario'.center(60)}\n'
            f'{'='*60}\n\n'
            f'{'Valor del inventario':-<45}${inventory_value:>15,.2f}\n'
            f'{'Inventario/ventas (0.17-0.25)':-<45}{stock_sell_ratio:>15,.2f}\n\n'
            f'{'-'*60}\n\n'
            f'{'Datos de ventas'.center(60)}\n'
            f'{'='*60}\n\n'
            f'{'Transaccion promedio':-<45}${sell_avg:>15,.2f}\n\n'
            f'{'Mas vendidos':-<45}\n{top3_text}\n'
            f'{'='*60}\n\n'
            )
        
        if datetime.date(int(year_),int(month_),1) < datetime.date.today().replace(day=1):
            self.db.montlyR.add_entry((date, report))
            self.db.save()

        return report, 'Reporte emitido con daots actuales'
    
class Barcode:
    def __init__(self, database:Database,product_id, part:str, model:str):
        self.path = database.path
        self.id = product_id
        self.name = part + '--' + model

        self.code128 = barcode.get_barcode_class('code128')
        self.barcode_folder = os.path.join(self.path,'Barcodes')
        self.options = {
            'font_size': 5,
            'text_distance': 5,
            }

        if not os.path.exists(self.barcode_folder):
            os.makedirs(self.barcode_folder)

    def Get_barcode(self)->str:
        '''
        generate barcode and save it into desire folder
        '''
        code = self.code128(self.id, writer=ImageWriter())
        code.save(os.path.join(self.barcode_folder,self.name),options=self.options)

        return 'codigo creado'

    def delete_barcode(self)->str:
        '''
        look for barcode and eliminate it from the desire folder 
        '''
        name = self.name + '.png'
        os.remove(os.path.join(self.barcode_folder,name))

        return 'codigo eliminado'