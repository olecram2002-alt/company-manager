import tkinter as tk
from functionalities import App_manager
from functools import partial
from tkinter import ttk

class App:
    def __init__(self,database_name):
        self.app_m = App_manager(database_name)
        self.root = tk.Tk()
        self.root.geometry('1500x1000')
        self.root.title('Gestor de empresa')

        #navigation menu
        self.nv_frame = tk.Frame(self.root, bg='grey')
        self.nv_frame.pack(side='top',fill='x')

        self.nv_frame.grid_columnconfigure(0, weight=1)
        self.nv_frame.grid_columnconfigure(1, weight=1)
        self.nv_frame.grid_columnconfigure(2, weight=1)

        self.inventory_button = tk.Button(self.nv_frame,
                                    text='Inventario', pady=10, font=('Arial',25),
                                    command=partial(self.open,''))
        
        self.transaction_button = tk.Button(self.nv_frame,
                                        text='Transacciones', pady=10, font=('Arial',25),
                                        command=partial(self.open,''))
        
        self.reports_button = tk.Button(self.nv_frame,
                                   text='Reportes', pady=10, font=('Arial',25),
                                   command=partial(self.open,''))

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

        #app parts
        self.inventory()
        self.transaction()
        self.reports()

        self.root.mainloop()

    def inventory(self):
        self.inventory_frame = tk.Frame(self.con_frame, bg='grey')

        #table style configuration
        style = ttk.Style()
        style.configure('Treeview', font=('Arial',20), rowheight=40)
        style.configure('Treeview.Heading', font=('Arial',20, 'bold'))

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
                                  command=partial(self.app_m.lookup_button,self, lookup_entry))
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
        self.tree_inv.column('model', width=100, anchor='w')
        self.tree_inv.column('part_name', width=300, anchor='w')
        self.tree_inv.column('quantity', width=50, anchor='center')
        self.tree_inv.column('price', width=50, anchor='center')
        self.tree_inv.column('cost', width=50, anchor='center')

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_inv.yview)
        self.tree_inv.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.tree_inv.pack(side="left", fill="both", expand=True)

        self.fill_inventory_table(self.app_m.db.inventory.fetch_all())

        #bottom part
        bottom_frame = tk.Frame(self.inventory_frame, bg='grey')
        bottom_frame.pack(side='bottom', fill='x')
        bottom_frame.grid_columnconfigure(0,weight=1)
        bottom_frame.grid_columnconfigure(1,weight=1)
        bottom_frame.grid_columnconfigure(2,weight=1)
        bottom_frame.grid_columnconfigure(3,weight=1)
        bottom_frame.grid_columnconfigure(4,weight=1)

        quantity_entry = GhostEntry(bottom_frame, placeholder='existencias', font=('Arial',30))
        quantity_entry.grid(row=0, column=0, padx=(10,5), pady=5, sticky='ew')

        price_entry = GhostEntry(bottom_frame, placeholder='precio', font=('Arial',30))
        price_entry.grid(row=0, column=2, padx=5, pady=5, sticky='ew')

        cost_entry = GhostEntry(bottom_frame, placeholder='costo', font=('Arial',30))
        cost_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')

        modify_button = tk.Button(bottom_frame,
                                  text='Modificar', font=('Arial',20),
                                  #modify function call
                                  command=partial(self.app_m.modify_inventry_button,self, price_entry, cost_entry, quantity_entry))
        modify_button.grid(row=0, column=3, padx=5, pady=5, sticky='ew',ipadx=100)

        delate_button = tk.Button(bottom_frame,
                                  text='Eliminar', font=('Arial',20),
                                  #delate function call
                                  command=partial(self.app_m.delate_entry_button,self.tree_inv, self.status_var))
        delate_button.grid(row=0, column=4, padx=(5,10), pady=5, sticky='ew',ipadx=100)

    def transaction(self):
        pass

    def reports(self):
        pass
    
    def open(self,menu):
        self.inventory_frame.pack(side='top', fill='both', expand=True)

    def clear_page(self):
        pass

    def fill_inventory_table(self, sql_list):

        data = sql_list

        for item in self.tree_inv.get_children():
            self.tree_inv.delete(item)

        for row in data:
            self.tree_inv.insert(
                parent='',
                index=tk.END,
                iid=row[0],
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
                                 command=partial(self.app_m.add_inventory_entry_button,self,popup,entry1,entry2,entry3,entry4,entry5,entry6))
        close_button.pack(fill='both', padx=10, pady=10)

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