from scipy.optimize import linear_sum_assignment
import numpy as np
import pandas as pd

class SeriesAssignment():
    """
    Create a recommendation to discover the best combination of demands and executors at the lowest cost.
    
    constructor:
        arr : array of costs or time that the executor requires to finish the request or demand.
    """
    def __init__(self, cost_array):
        self.cost_array = np.array(cost_array)
    
    def execute(self):
        """
        Returns:
            demand number (index): list
            list of demand or request indexes, starting from 0
            
            executor number (index): list
            list of executor indexes, starting from 0
            
            total_cost : int
            Total cost or time required for executors to complete requests or demands
        """
        demand_ind, executor_ind = linear_sum_assignment(self.cost_array)
        
        for i, j in zip(demand_ind, executor_ind):
            print(f"demand {i} => executor {j}")
            
        total_cost = self.cost_array[demand_ind, executor_ind].sum()
        print(f"Total cost : {total_cost}")
        
        return demand_ind, executor_ind, total_cost
    
class ParallelAssignment():
    """
    Create a recommendation to discover the best combination of demands and executors at the lowest cost.
    
    constructor:
        arr : array of costs or time that the executor requires to finish the request or demand.
        max_time : max time or cost of execution.
    """
    def __init__(self, arr, max_time):
        self.arr = arr
        self.arr_cp = arr.copy()
        self.max_time = max_time
        self.times = {str(i + 1):0 for i in range(arr.shape[1])} # executor total work time (cost)
        self.times_arr = {str(i + 1):[] for i in range(arr.shape[1])} # execution times (costs) list
        self.machines = {str(i + 1):[] for i in range(arr.shape[1])} # executors work list
    
    def execute(self):
        """
        Distribute demands among executors efficiently (with less labor time or cost) while remaining within the time or cost limit.
        """
        for i in range(len(self.arr_cp)):
            while True:
                row_elements = self.arr_cp[i] # capture the row elements
                min_idx = np.argmin(row_elements) # get the index (executor) of the lower cost
                
                # if the executor with the min_idx total times + min_idx times is less than max _time
                if row_elements[min_idx] + self.times[str(min_idx + 1)] <= self.max_time:
                    # add total executor times (works)
                    self.times[str(min_idx + 1)] += row_elements[min_idx]
                    # capture the execution time (cost) and append it to executor times (cost) array
                    self.times_arr[str(min_idx + 1)].append(row_elements[min_idx])
                    # capture the request (demand) and append it to machines work list
                    self.machines[str(min_idx + 1)].append(i + 1)
                    break
                
                else:
                    row_elements[min_idx] = 99999999
                    break
                
    def show_times_table(self):
        
        # capture the max length of column's elements
        lengths = []
        for i in self.times_arr.keys():
            lengths.append(len(self.times_arr[i]))
        
        lengths = np.array(lengths)
        max_elements_lengths = lengths[np.argmax(lengths)]
        
        
        # if there is a column with length is lower than max length
        # fill with 0 till it's length is equal to max length
        for i in self.times_arr.keys():
            if len(self.times_arr[i]) < max_elements_lengths:
                gap = max_elements_lengths - len(self.times_arr[i])
                for j in range(gap):
                    self.times_arr[i].append(0)
        
        times_table = pd.DataFrame(self.times_arr)
        times_table.index = [''] * len(times_table)
        total_times = pd.DataFrame(self.times, index=["Total"])
        times_table = pd.concat([times_table, total_times], axis=0)
        times_table.columns = times_table.columns.map(lambda x: "machine " + x)
        
        return times_table
    
    def show_machines_table(self):
        # machines table
        lengths = []
        for i in self.machines.keys():
            lengths.append(len(self.machines[i]))
        
        lengths = np.array(lengths)
        max_elements_length = lengths[np.argmax(lengths)]
        
        for i in self.machines.keys():
            if len(self.machines[i]) < max_elements_length:
                gap = max_elements_length - len(self.machines[i])
                for j in range(gap):
                    self.machines[i].append(0)
        
        machine_table = pd.DataFrame(self.machines)
        machine_table.columns = machine_table.columns.map(lambda x: "machine " + x)
        machine_table.index = [''] * len(machine_table)
        
        return machine_table