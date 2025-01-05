import pandas as pd
import numpy as np
from scipy.optimize import linear_sum_assignment
from namaapackage.operational.OperationalTools import ParallelAssignment

x = [
    [12, 18, 22],
    [22, 26, 18],
    [12, 8, 18],
    [18, 24, 27],
    [18, 20, 24],
    [15, 22, 20],
    [13, 11, 17],
    [10, 8, 12]
    ]

x = np.array(x)

pa = ParallelAssignment(x, 35)
pa.execute()
times_table = pa.show_times_table()
machines_table = pa.show_machines_table()

print(pa.times_arr)
print(pa.machines)
print(times_table)
print(machines_table)