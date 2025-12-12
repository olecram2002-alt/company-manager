from database_func import Database
import tkinter as tk
from tkinter import ttk

class App_manager:
    def __init__(self,database_name):
        self.db = Database(database_name)
        self.report = Report_creator(self.db)

    def lookup_button(self, app, product_id):
        print(app.root.winfo_rgb(product_id['fg']))
        if product_id['fg'] != 'grey':
            id = product_id.get()

        app.fill_inventory_table(self.db.inventory.fetch_product(str(id)))

    def add_inventory_entry_button(self, app, popup, id_e, model_e, part_e, quantity_e, cost_e, price_e):
        id = id_e.get()
        model = model_e.get()
        part = part_e.get()
        quantity = quantity_e.get()
        cost = cost_e.get()
        price = price_e.get()

        check = [id,model,part,quantity,cost,price]

        entries = self.db.inventory.fetch_all()

        for entry in entries:
            if entry[0] == id:
                app.status_var.set(f'Item {id} ya existe en el inventario')
                return
            
        for item in check:
            if item == '':
                app.status_var.set('Todas las casillas deben de ser llenadas')
                return
            
        self.db.inventory.add_entry((str(id),str(model),str(part),int(quantity),float(cost),float(price)))
        self.db.save()
        popup.destroy()
        app.fill_inventory_table(self.db.inventory.fetch_all())
        app.status_var.set(f'Item {id} fue agregado al inventario exitosamente')

    def modify_inventry_button(self, app, price_entry, cost_entry, quantity_entry):

        item = app.tree_inv.selection()
        check_placeholder = False
        parameters = [price_entry,cost_entry,quantity_entry]

        if not item:
            app.status_var.set('No hay ningun item selectionado')
            return
        elif len(item) > 1:
            app.status_var.set('Solo se puede modificar un item a la vez')
            return
        for parameter in parameters:
            if app.root.winfo_rgb(parameter['fg']) == app.root.winfo_rgb('black'):
                if check_placeholder:
                    app.status_var.set('Solo se puede modificar un parametro a la vez')
                    return
                else: check_placeholder = True

        price = price_entry.get()
        cost = cost_entry.get()
        quantity = quantity_entry.get()
        
        product_id = item[0]

        if app.root.winfo_rgb(cost_entry['fg']) == app.root.winfo_rgb('black'):
            self.db.inventory.modify(product_id,'cost',float(cost))
            app.status_var.set(f'Item {product_id} ahora tiene un costo de :{cost}')

        elif app.root.winfo_rgb(price_entry['fg']) == app.root.winfo_rgb('black'):
            self.db.inventory.modify(product_id,'price',float(price))
            app.status_var.set(f'Item {product_id} ahora tiene un precio de :{price}')

        elif app.root.winfo_rgb(quantity_entry['fg']) == app.root.winfo_rgb('black'):
            self.db.inventory.modify(product_id,'quantity',int(quantity))
            app.status_var.set(f'Item {product_id} ahora tiene {quantity} existencias')

        self.db.save()
        app.fill_inventory_table(self.db.inventory.fetch_all())

    def delate_entry_button(self, tree_widget, status_var):
        item = tree_widget.selection()

        if not item:
            status_var.set('No hay ningun item selectionado')
            return

        product_id = item[0]

        self.db.inventory.delate_entry(product_id)
        self.db.save()
        status_var.set(f'item {product_id} fue eliminado correctamente')

        tree_widget.delete(product_id)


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
