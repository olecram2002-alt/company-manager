import tkinter as tk
import logic
from database_func import Database
from functools import partial
from tkinter import ttk,messagebox
from datetime import date, datetime

class App:
    def __init__(self,database_name):
        self.app_m = App_manager(database_name,self)
        self.root = tk.Tk()
        self.root.geometry('2000x1000')
        self.root.title('Gestor de empresa')
        self.root.option_add('*TCombobox*Listbox.font', ('Arial',20))

        #table style configuration
        style = ttk.Style()
        style.configure('Treeview', font=('Arial',20), rowheight=40)
        style.configure('Treeview.Heading', font=('Arial',20, 'bold'))

        #navigation menu
        self.nv_frame = tk.Frame(self.root, bg='grey')
        self.nv_frame.pack(side='top',fill='x')

        self.nv_frame.grid_columnconfigure(0, weight=1)
        self.nv_frame.grid_columnconfigure(1, weight=1)
        self.nv_frame.grid_columnconfigure(2, weight=1)

        self.inventory_button = tk.Button(self.nv_frame,
                                    text='Inventario', pady=10, font=('Arial',25),
                                    command=partial(self.button_helper1,'inventory'))
        
        self.transaction_button = tk.Button(self.nv_frame,
                                        text='Transacciones', pady=10, font=('Arial',25),
                                        command=partial(self.button_helper1,'transaction'))
        
        self.reports_button = tk.Button(self.nv_frame,
                                   text='Reportes', pady=10, font=('Arial',25),
                                   command=partial(self.button_helper1,'reports'))

        self.inventory_button.grid(row=0, column=0, padx=5, pady=5, sticky='ew')
        self.transaction_button.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        self.reports_button.grid(row=0, column=2, padx=5, pady=5, sticky='ew')

        #status bar
        self.status_var = tk.StringVar()
        self.status_var.set('Futuros mensajes apareceran aqui')
        self.st_frame = tk.Frame(self.root, bg='grey')
        self.st_frame.pack(side='bottom',fill='x')

        self.status_label = tk.Label(self.st_frame,
                                     textvariable=self.status_var, anchor='w', font=('Arial',20),
                                     pady=5, bg="#D2CFCF")
        self.status_label.pack(side='bottom', fill='x')

        #cointener 

        self.con_frame = tk.Frame(self.root, bg='grey')
        self.con_frame.pack(side='top', fill='both', expand=True)


        self.root.mainloop()

#main parts
    def inventory(self):
        self.inventory_frame = tk.Frame(self.con_frame, bg='grey')

        #look up part
        lookup_frame = tk.Frame(self.inventory_frame, bg='grey')
        lookup_frame.pack(side='top', fill='x')
        lookup_frame.grid_columnconfigure(0, weight=1)
        lookup_frame.grid_columnconfigure(1, weight=5)
        lookup_frame.grid_columnconfigure(2,weight=1)

        new_entry_button = tk.Button(lookup_frame,
                                     text='Nuevo producto', font=('Arial',20),
                                     #new inventory function call
                                     command=self.new_entry_popup)
        new_entry_button.grid(row=0, column=0, padx=(10,5), pady=5, sticky='ew')

        lookup_entry = GhostEntry(lookup_frame, placeholder='ID', font=('Arial',20))
        lookup_entry.grid(row=0, column=1, padx=(800,5), pady=5, sticky='ew')

        lookup_button = tk.Button(lookup_frame,
                                  text='Buscar', font=('Arial',20),
                                  #lookup function call
                                  command=partial(self.app_m.lookup_button,lookup_entry))
        lookup_button.grid(row=0, column=2, padx=(5,10), pady=5, sticky='ew')

        #table
        table_frame = tk.Frame(self.inventory_frame, bg='grey')
        table_frame.pack(side='top', fill='both', expand=True, padx=20, pady=20)

        colum_names = ('product_id','model','part_name','quantity','cost','price')

        self.tree_inv = ttk.Treeview(table_frame, columns=colum_names, show='headings')

        self.tree_inv.heading('product_id',text='ID')
        self.tree_inv.heading('model', text='Modelo')
        self.tree_inv.heading('part_name', text='Parte')
        self.tree_inv.heading('quantity', text='Existencia')
        self.tree_inv.heading('cost', text='Costo')
        self.tree_inv.heading('price', text='Precio')

        self.tree_inv.column('product_id', width=100, anchor='center')
        self.tree_inv.column('model', width=200, anchor='w')
        self.tree_inv.column('part_name', width=300, anchor='w')
        self.tree_inv.column('quantity', width=50, anchor='center')
        self.tree_inv.column('price', width=50, anchor='center')
        self.tree_inv.column('cost', width=50, anchor='center')

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_inv.yview)
        self.tree_inv.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.tree_inv.pack(side="left", fill="both", expand=True)

        self.fill_table(self.app_m.db.inventory.fetch_all(),self.tree_inv)

        #bottom part
        bottom_frame = tk.Frame(self.inventory_frame, bg='grey')
        bottom_frame.pack(side='bottom', fill='x')
        bottom_frame.grid_columnconfigure(0,weight=1)
        bottom_frame.grid_columnconfigure(1,weight=1)
        bottom_frame.grid_columnconfigure(2,weight=1)
        bottom_frame.grid_columnconfigure(3,weight=1)
        bottom_frame.grid_columnconfigure(4,weight=1)

        price_entry = GhostEntry(bottom_frame, placeholder='precio', font=('Arial',30))
        price_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        cost_entry = GhostEntry(bottom_frame, placeholder='costo', font=('Arial',30))
        cost_entry.grid(row=0, column=0, padx=5, pady=5, sticky='ew')

        modify_button = tk.Button(bottom_frame,
                                  text='Modificar', font=('Arial',20),
                                  #modify function call
                                  command=partial(self.app_m.modify_entry_button, price_entry, cost_entry))
        modify_button.grid(row=0, column=3, padx=5, pady=5, sticky='ew',ipadx=100)

        delete_button = tk.Button(bottom_frame,
                                  text='Eliminar', font=('Arial',20),
                                  #delate function call
                                  command=self.app_m.delete_entry_button)
        delete_button.grid(row=0, column=4, padx=(5,10), pady=5, sticky='ew',ipadx=100)

    def transaction(self):
        self.transaction_frame = tk.Frame(self.con_frame, bg = 'grey')

        #small label
        label_frame = tk.Frame(self.transaction_frame, bg='grey')
        label_frame.pack(side='top', fill='x')

        label = tk.Label(label_frame, text='Nueva transaccion', font=('Arial',20,), bg='white').pack()
        
        #new transaction part
        new_transaction_frame = tk.Frame(self.transaction_frame, bg = 'grey')
        new_transaction_frame.pack(side='top', fill='x')

        for col in range(6):
            new_transaction_frame.grid_columnconfigure(col,weight=1)
        
        id_entry = GhostEntry(new_transaction_frame, placeholder='Id', font=('Arial',20))
        id_entry.grid(row=0, column=0, padx=5, pady=5, sticky='ew')

        date_entry = tk.Entry(new_transaction_frame, font=('Arial',20))
            # Output: 2025-12-15 (depending on your current date)
        date_entry.insert(0,f'{date.today()}')
        date_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        quantity_entry = tk.Entry(new_transaction_frame, font=('Arial',20))
            #output defoult 1
        quantity_entry.insert(0,'1')
        quantity_entry.grid(row=0, column=2, padx=5, pady=5, sticky='ew')

        sell_var = tk.BooleanVar()
        sell_check = tk.Checkbutton(new_transaction_frame, text='venta', variable=sell_var, font=('Arial',20))
        sell_check.grid(row=0, column=3, padx=5, pady=5, sticky='ew')

        merc_var = tk.BooleanVar()
        merc_check = tk.Checkbutton(new_transaction_frame, text='mercadolibre', variable=merc_var, font=('Arial',20))
        merc_check.grid(row=0, column=4, padx=5, pady=5, sticky='ew')

        submit_button = tk.Button(new_transaction_frame,
                                  text='Agregar', font=('Arial',20),
                                  #submit transaction func call here
                                  command=partial(self.app_m.new_transaction_button,id_entry,quantity_entry,date_entry,sell_var,merc_var))
        submit_button.grid(row=0, column=5, padx=5, pady=5, sticky='ew')

        #table part
        table_frame = tk.Frame(self.transaction_frame, bg='grey')
        table_frame.pack(side='top', fill='both', expand=True)

        column_names = ['date','product_id','quantity','price','type','transaction_id']

        self.tree_trans = ttk.Treeview(table_frame, columns=column_names, show='headings')

        self.tree_trans.heading('date', text='Fecha')
        self.tree_trans.heading('product_id', text='Id producto')
        self.tree_trans.heading('quantity', text='Cantidad')
        self.tree_trans.heading('price', text='Precio')
        self.tree_trans.heading('type', text='Tipo')
        self.tree_trans.heading('transaction_id', text='')

        self.tree_trans.column('date', width=100, anchor='center')
        self.tree_trans.column('product_id', width=100, anchor='center')
        self.tree_trans.column('quantity', width=50, anchor='center')
        self.tree_trans.column('price', width=50, anchor='center')
        self.tree_trans.column('type', width=100, anchor='center')
        self.tree_trans.column('transaction_id', width=0, stretch=tk.NO)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_trans.yview)
        self.tree_trans.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.tree_trans.pack(side="left", fill="both", expand=True)

        self.fill_table(self.app_m.db.transactions.fetch_all(),self.tree_trans)

        #look up part
        lookup_frame = tk.Frame(self.transaction_frame, bg='grey')
        lookup_frame.pack(side='bottom', fill='x')
        lookup_frame.grid_columnconfigure(5,weight=1)

        id_lookup = GhostEntry(lookup_frame, placeholder='Id', font=('Arial',20))
        id_lookup.grid(row=0, column=0, padx=5, pady=5, sticky='ew')

        year_options = ['']
        _=2024
        while _ < date.today().year:
            _+= 1
            year_options.append(str(_))

        year_lookup = ttk.Combobox(lookup_frame, values=year_options, font=('Arial',20), width=4)
        year_lookup.grid(row=0, column=1, padx=5, pady=5, sticky='e')

        month_options = ['']+[f'{n:02}' for n in range(1,13)]
        month_lookup = ttk.Combobox(lookup_frame, values=month_options, font=('Arial',20), width=3)
        month_lookup.grid(row=0, column=2, padx=5, pady=5, sticky='e')

        day_options = ['']+[f'{n:02}' for n in range(1,32)]
        day_lookup = ttk.Combobox(lookup_frame, values=day_options, font=('Arial',20), width=3)
        day_lookup.grid(row=0, column=3, padx=5, pady=5, sticky='e')

        type_options = ['','Venta','Venta-M','Compra']
        type_lookup = ttk.Combobox(lookup_frame, values=type_options, font=('Arial',20), width=6)
        type_lookup.grid(row=0, column=4, padx=5, pady=5, sticky='e')

        delete_button = tk.Button(lookup_frame,
                                  text='Eliminar', font=('Arial',20),
                                  #delate transaction func call
                                  command=self.app_m.delete_trans_button)
        delete_button.grid(row=0, column=6, padx=5, pady=5, sticky='w')

        lookup_button = tk.Button(lookup_frame,
                                  text='Buscar', font=('Arial',20),
                                  #look_up transaction func call
                                  command=partial(self.app_m.lookup_trans_button,id_lookup,year_lookup,month_lookup,day_lookup,type_lookup))
        lookup_button.grid(row=0, column=7, padx=5, pady=5, sticky='w')

    def reports(self):
        self.report_frame = tk.Frame(self.con_frame, bg='grey')
        
        self.report_frame.grid_columnconfigure(0,weight=0)
        self.report_frame.grid_columnconfigure(1,weight=1)

        monthly_report_button = tk.Button(self.report_frame,
                                          text='Reporte mensual', font=('Arial',20),
                                          #monthly repot call
                                          command=partial(self.report_popup,'monthly_report'))
        
        monthly_report_button.grid(column=0, row=0, padx=40, pady=40, sticky='w')

        monthly_report_label = tk.Label(self.report_frame, font=('Arial',20),
                                        text='Reporte completo de los movimientos del mes. Incluye, sueldos, ganancia neta, ' \
                                        'ganancia bruta y  valor actual del inventario',
                                        justify='left', wraplength=1000)
        monthly_report_label.grid(column=1, row=0, padx=40, pady=40)

        dead_stock_report_button = tk.Button(self.report_frame,
                                             text='Inventario muerto', font=('Arial',20),
                                             #dead stock func call
                                             command=partial(self.report_popup,'dead stock'))
        
        dead_stock_report_button.grid(column=0, row=1, padx=40, pady=40, sticky='w')

        dead_stock_label = tk.Label(self.report_frame, font=('Arial',20),
                                    text='Devuelve todos los objetos en el inventario'\
                                    ' que llevan mas de 3 meses sin ser vendidos',
                                    justify='left', wraplength=1000)
        
        dead_stock_label.grid(column=1, row=1, padx=40, pady=40)
        
#aid app functionalities   
    def button_helper1(self, menu):
        self.clear_page()
        open_menu = getattr(self, menu)
        open_menu()
        self.open(menu)

    def open(self, menu):
        if menu == 'inventory':
            self.inventory_frame.pack(side='top', fill='both', expand=True)
        elif menu == 'transaction':
            self.transaction_frame.pack(side='top', fill='both', expand=True)
        elif menu == 'reports':
            self.report_frame.pack(side='top', fill='both', expand=True)

    def clear_page(self):
        for widget in self.con_frame.winfo_children():
            widget.destroy()
        
    def fill_table(self, data, tree_object:ttk.Treeview):

        for item in tree_object.get_children():
            tree_object.delete(item)

        for i,row in enumerate(data):
            if hasattr(self, 'tree_inv') and tree_object is self.tree_inv:
                idd = row[0]
            elif hasattr(self, 'tree_trans') and tree_object is self.tree_trans:
                idd = row[5]

            tree_object.insert(
                parent='',
                index=tk.END,
                iid=idd,
                values=row)

    def new_entry_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title('nuevo producto')
        popup.geometry('500x450')

        title= tk.Label(popup, text= 'nuevo producto', font=('Arial',20,)).pack(fill='x')

        frame = tk.Frame(popup, bg='grey')
        frame.pack(fill='both')
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_columnconfigure(1,weight=3)

        label1 = tk.Label(frame,text='Id', font=('Arial',20,), bg='grey').grid(row=0, column=0, padx=(10,5), pady=5, sticky='ew')
        label2 = tk.Label(frame,text='Modelo', font=('Arial',20,), bg='grey').grid(row=1, column=0, padx=(10,5), pady=5, sticky='ew')
        label3 = tk.Label(frame,text='Parte', font=('Arial',20,), bg='grey').grid(row=2, column=0, padx=(10,5), pady=5, sticky='ew')
        label4 = tk.Label(frame,text='Cantidad', font=('Arial',20,), bg='grey').grid(row=3, column=0, padx=(10,5), pady=5, sticky='ew')
        label5 = tk.Label(frame,text='Costo', font=('Arial',20,), bg='grey').grid(row=4, column=0, padx=(10,5), pady=5, sticky='ew')
        label6 = tk.Label(frame,text='precio', font=('Arial',20,), bg='grey').grid(row=5, column=0, padx=(10,5), pady=5, sticky='ew')

        entry1 = tk.Entry(frame, font=('Arial',20,))
        entry1.grid(row=0, column=1, padx=(5,10), pady=5, sticky='ew')
        entry2 = tk.Entry(frame, font=('Arial',20,))
        entry2.grid(row=1, column=1, padx=(5,10), pady=5, sticky='ew')
        entry3 = tk.Entry(frame, font=('Arial',20,))
        entry3.grid(row=2, column=1, padx=(5,10), pady=5, sticky='ew')
        entry4 = tk.Entry(frame, font=('Arial',20,))
        entry4.grid(row=3, column=1, padx=(5,10), pady=5, sticky='ew')
        entry5 = tk.Entry(frame, font=('Arial',20,))
        entry5.grid(row=4, column=1, padx=(5,10), pady=5, sticky='ew')
        entry6 = tk.Entry(frame, font=('Arial',20,))
        entry6.grid(row=5, column=1, padx=(5,10), pady=5, sticky='ew')

        close_button = tk.Button(popup,
                                 text='agregar producto', font=('Arial',30,),
                                 #new entry func call
                                 command=partial(self.app_m.add_inventory_entry_button,popup,entry1,entry2,entry3,entry4,entry5,entry6))
        close_button.pack(fill='both', padx=10, pady=10)

    def report_popup(self,report:str):
        popup = tk.Toplevel(self.root)
        popup.geometry('200x150')

        frame = tk.Frame(popup, bg='grey')
        frame.pack(side='top', fill='both', expand=True)

        match report:

            case 'monthly_report':
                popup.title('Reporte mensual')

                month_entry = GhostEntry(frame, placeholder='YYYY-MM', font=('Arial',20))
                month_entry.pack(side='top', padx=10, pady=10)
                func = partial(self.app_m.report_display, popup, 'monthly', month_entry)
            
                done_button = tk.Button(frame,
                                        text='Listo', font=('Arial',20),
                                        command=func)
                done_button.pack(side='top', pady=10)

            case 'dead stock':
                popup.title('Inventario muerto')
                self.app_m.report_display(popup, 'dead stock',None)

class App_manager:
    def __init__(self,database_name,app:App):
        self.db = Database(database_name)
        self.app = app
    
    #inventory
    def lookup_button(self, product_id:tk.Entry):
        if product_id['fg'] != 'grey':
            id_ = product_id.get()
        else:
            self.app.fill_table(self.db.inventory.fetch_all(),self.app.tree_inv)
            return

        self.app.fill_table(self.db.inventory.fetch_product(id_),self.app.tree_inv)
        product_id.delete(0, 'end')

    def add_inventory_entry_button(self,popup:tk.Toplevel, id_e:tk.Entry, model_e:tk.Entry, part_e:tk.Entry, quantity_e:tk.Entry, cost_e:tk.Entry, price_e:tk.Entry):
        id = id_e.get()
        model = model_e.get()
        part = part_e.get()
        quantity = quantity_e.get()
        cost = cost_e.get()
        price = price_e.get()

        parameters = [id,model,part,quantity,cost,price]

        for parameter in parameters:
            if parameter == '':
                self.app.status_var.set(f'todas las entradas deben ser llenadas')

        item = logic.Product(self.db,id)

        message = item.new_product(id,model,part,int(quantity),float(cost),float(price))

        self.app.status_var.set(message)

        popup.destroy()
        self.app.fill_table(self.db.inventory.fetch_all(), self.app.tree_inv)

    def modify_entry_button(self, price_e:tk.Entry, cost_e:tk.Entry):
        price = price_e.get()
        cost = cost_e.get()
        selection = self.app.tree_inv.selection()

        if not selection:
            self.app.status_var.set('No hay ningun item selectionado')
            return

        if len(selection) > 1:
            self.app.status_var.set('Solo se puede modificar un item a la vez')
            return
        
        product_id = selection[0]
        item = logic.Product(self.db,product_id)

        parameters = {}

        if price_e['fg'] != 'grey':
            try:parameters['price'] = float(price)
            except ValueError:
                self.app.status_var.set('precio debe de ser un numero')

        if cost_e['fg'] != 'grey':
            try:parameters['cost'] = float(cost)
            except ValueError:
                self.app.status_var.set('costo debe de ser un numero')

        message = item.modify(**parameters)
        self.app.status_var.set(message)
        self.app.fill_table(self.db.inventory.fetch_all(), self.app.tree_inv)
        price_e.delete(0, 'end')
        cost_e.delete(0, 'end')

    def delete_entry_button(self):
        selection = self.app.tree_inv.selection()
        if not selection:
            self.app.status_var.set('no hay ningun item selecionado')
            return
        
        response = messagebox.askyesno('confirmacion',f'estas seguro')

        if response:
            item = logic.Product(self.db, selection[0])
            self.app.status_var.set(item.delete())
            self.app.fill_table(self.db.inventory.fetch_all(), self.app.tree_inv)
        else:
            return

    #transaction
    def delete_trans_button(self):
        selection = self.app.tree_trans.selection()

        if not selection:
            self.app.status_var.set('no hay ningun item selecionado')
            return
        elif len(selection) > 1:
            self.app.status_var.set('Selecione una transaccion a la vez')
            return
        
        _ = self.app.tree_trans.item(selection[0])
        item = _['values']

        response = messagebox.askyesno('confirmacion',f'estas seguro')

        if response:
            trans = logic.Transaction(self.db, item[1])
            self.app.status_var.set(trans.delete(item[5],item[2],item[4]))
            self.app.fill_table(self.db.transactions.fetch_all(), self.app.tree_trans)
        else:
            return

    def new_transaction_button(self, id_e:tk.Entry, quantity_e:tk.Entry, date_e:tk.Entry, sell_var:tk.BooleanVar, merc_var:tk.BooleanVar):
        check = False

        #entry validity check
        if id_e['fg'] != 'grey':
            id_ = id_e.get()
        else:
            check = True
        if quantity_e.get() == '' or date_e.get() == '':
            check = True
        if check:
            self.app.status_var.set('Todos los parametros deben ser llenados')
            return
        
        try:
            datetime.strptime(date_e.get(),'%Y-%m-%d')
        except ValueError:
            self.app.status_var.set('Ingrese la fecha en el siguiente formato "YYYY-MM-DD"')
            return

        #data preparation
        if sell_var.get():
            quantity = -int(quantity_e.get())
            if merc_var.get():
                type_ = 'Venta-M'
            else:
                type_ = 'Venta'
        else:
            quantity = int(quantity_e.get())
            type_ = 'Compra'

        trans = logic.Transaction(self.db,id_)

        message = trans.new_transaction(quantity,date_e.get(),type_)
        self.app.status_var.set(message)
        self.app.fill_table(self.db.transactions.fetch_all(),self.app.tree_trans)

    def lookup_trans_button(self, id_e:tk.Entry, year_e:ttk.Combobox, month_e:ttk.Combobox, day_e:ttk.Combobox, type_e:ttk.Combobox):
        parameters = {}
        check_dict = {'year':year_e,'month':month_e,'day':day_e,'type':type_e}

        if id_e['fg'] != 'grey':
            parameters['product_id'] = id_e.get()

        for key,value in check_dict.items():
            if value.get() != '':
                parameters[key] = value.get()

        if parameters:
            data = self.db.transactions.fetch_parameter(**parameters)
        else:
            data = self.db.transactions.fetch_all()

        if len(data) < 1:
            self.app.status_var.set('Ninguna transaction fue encontrada con estos parametros')
            return
        
        self.app.fill_table(data,self.app.tree_trans)

    #reports
    def report_display(self, popup:tk.Toplevel, report_type, date_e:tk.Entry):
        report = logic.Report(self.db)
        match report_type:
            case 'monthly':
                if date_e['fg'] != 'grey':
                    date_ = date_e.get()
                else:
                    self.app.status_var.set('debe ingresar una fecha')
                    return
                func = partial(report.monthly_report,date_)
            
            case 'dead stock':
                func = partial(report.dead_stock_report)
        
        for widget in popup.winfo_children():
            widget.destroy()

        popup.geometry('640x1000')

        text=tk.StringVar()
        report_display = tk.Label(popup, textvariable=text, font=('Consolas', 14), anchor='nw', justify='left', 
                                  padx=10, pady=10, borderwidth=2)
        report_display.pack(fill='both', expand=True)

        report_text, check = func()

        text.set(report_text)

        self.app.status_var.set(check)

#app helper classes
class GhostEntry(tk.Entry):
    def __init__(self, master=None, placeholder="PLACEHOLDER", color='grey', **kwargs):
        super().__init__(master, **kwargs)

        self.placeholder = placeholder
        self.placeholdercolor = color
        self.default_color = self['fg']

        self.put_placeholder()

        self.bind("<FocusIn>", self.foc_in)
        self.bind("<FocusOut>", self.foc_out)

    def put_placeholder(self):
        self.insert(0,self.placeholder)
        self['fg'] = self.placeholdercolor

    def foc_in(self, *args):
        if self['fg'] == self.placeholdercolor:
            self.delete(0, 'end')
            self['fg'] = self.default_color

    def foc_out(self, *args):
        if self.get() == '':
            self.put_placeholder()


if __name__ == '__main__':
    App('debug_db')