import pandas as pd
import os

class Material:
    def __init__(self, date, inventory, inventory_code, quantity, price):
        self.date = date
        self.inventory = inventory
        self.inventory_code = inventory_code
        self.quantity = quantity
        self.price = price
        self.total = quantity * price

class InventoryFIFO:
    def __init__(self, df):
        self.inventory = {}
        self.out_material = {}
        self.df = df
    
    def filter_data(self, date_from, date_to):
        date_from = pd.to_datetime(date_from, format="%Y/%m/%d")
        date_to = pd.to_datetime(date_to, format="%Y/%m/%d")
        
        self.df = self.df[(self.df["date"] >= date_from) & (self.df["date"] <= date_to)]

    def add_material(self, material, status):
        if status == "in":
            if material.inventory_code not in self.inventory:
                self.inventory[material.inventory_code] = []
            self.inventory[material.inventory_code].append(material)
        else:
            if material.inventory_code not in self.out_material:
                self.out_material[material.inventory_code] = []
            self.out_material[material.inventory_code].append(material)
    
    def input_data(self):
        for idx, row in self.df.iterrows():
            if row['status'] == "barang masuk":
                self.add_material(Material(row['date'], row['status'], row['inventory code'], row['quantity'], row['price']), "in")
            elif row['status'] == "barang keluar":
                cost, minus_quantity = self.remove_material(row['inventory code'], row['quantity'], row['date'])
            elif row['status'] == "barang return":
                self.return_material(Material(row['date'], row['status'], row['inventory code'], row['quantity'], row['price']))
    

    def remove_material(self, inventory_code, quantity, date):
        if inventory_code not in self.inventory or not self.inventory[inventory_code]:
            raise ValueError("No inventory available for the given code")
        
        total_material_quantity = 0
        for i in self.inventory[inventory_code]:
            total_material_quantity += i.quantity

        total_cost = 0
        minus_quantity = 0
        out_quantity = 0
        while quantity > 0 and self.inventory[inventory_code]:
            for i in range(len(self.inventory[inventory_code])):
                current_material = self.inventory[inventory_code][i]
                if total_material_quantity >= quantity:
                    if current_material.quantity < quantity:
                        quantity -= current_material.quantity
                        out_quantity = current_material.quantity
                        current_material.quantity = 0
                        total_cost += current_material.total
                        self.add_material(Material(date, 
                                                   "barang keluar", 
                                                    current_material.inventory_code,
                                                    out_quantity, 
                                                    current_material.price), "out")
                        
                    else:
                        current_material.quantity -= quantity
                        total_cost += quantity * current_material.price
                        current_material.total = current_material.quantity * current_material.price
                        out_quantity = quantity
                        quantity = 0
                        self.add_material(Material(date, 
                                                   "barang keluar", 
                                                    current_material.inventory_code,
                                                    out_quantity, 
                                                    current_material.price), "out")
                        break
                # jika total material quantity kurang dari quantity(kebutuhan ruang produksi)        
                else:
                    if current_material.quantity < quantity:
                        out_quantity += quantity
                        quantity -= current_material.quantity
                        minus_quantity += quantity
                        current_material.quantity = 0
                        total_cost += current_material.total
                        self.add_material(Material(date, 
                                                   "barang keluar", 
                                                    current_material.inventory_code,
                                                    out_quantity, 
                                                    current_material.price), "out")
                

        return total_cost, minus_quantity

    def return_material(self, material):
        current_material = self.inventory[material.inventory_code][-1]
        self.add_material(Material(material.date, 
                                   material.inventory,
                                   material.inventory_code, material.quantity, 
                                   current_material.price), "in")

    def get_inventory(self, inventory_code):
        return list(self.inventory.get(inventory_code, []))
    
    def get_removed(self, inventory_code):
        return list(self.out_material.get(inventory_code, []))
    
    def simplify_material(self, material):
        new_material = {}
        for inv_code in material.keys():
            for inv in material[inv_code]:
                date = inv.date
                status = inv.inventory
                invent_code = inv.inventory_code
                qty = inv.quantity
                price = inv.price
                total = inv.total
                
                data = [date, status, invent_code, qty, price, total]
                
                if inv_code not in new_material.keys():
                    new_material[inv_code] = []
                    new_material[inv_code].append(data)
                else:
                    new_material[inv_code].append(data)

        return new_material

    def to_material_df(self, simplified_material, show_zeros: bool):
        new_material = {"date":[],
                        "status":[],
                        "inventory code":[],
                        "quantity":[],
                        "price":[],
                        "total":[]}
        
        for inv_code in simplified_material.keys():
            for item in simplified_material[inv_code]:
                new_material["date"].append(item[0])
                new_material["status"].append(item[1])
                new_material["inventory code"].append(item[2])
                new_material["quantity"].append(item[3])
                new_material["price"].append(item[4])
                new_material["total"].append(item[5])
        
        material_df = pd.DataFrame(new_material)
        material_df.sort_values(by="inventory code", inplace=True)
        material_df.reset_index(inplace=True)
        del material_df['index']
        
        if not show_zeros:
            material_df = material_df[material_df["quantity"] > 0]
        
        def to_spreadsheet(remaining_material_df:pd.DataFrame, out_material_df:pd.DataFrame) -> pd.ExcelFile:
            with pd.ExcelWriter(os.path.join(os.getcwd(), "material cost.xlsx")) as writer:
                remaining_material_df.to_excel(writer, 
                                               sheet_name="remaining material", 
                                               index=False)
                out_material_df.to_excel(writer, 
                                         sheet_name="out material", 
                                         index=False)
        
        return material_df