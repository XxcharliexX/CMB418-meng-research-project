# -*- coding: utf-8 -*-
"""
Brandão 2025 F3: build the system, simulate it and draw the PFD.
Chemicals, streams and units are defined in brandao_f3.py.
"""
import biosteam as bst
import brandao_f3   # runs brandao_f3.py: sets up chemicals, streams and units

import os
os.makedirs('output', exist_ok=True)   # creates the output folder if it doesn't exist yet

# %% System
f3_sys = bst.main_flowsheet.create_system('brandao_f3')
f3_sys.simulate()
f3_sys.show()

# %% Product
product = brandao_f3.D1.outs[1]
product.show(flow='kg/hr', composition=True, N=30)

# %% PFD
f3_sys.diagram(file='output/brandao_f3_pfd', format='png')
f3_sys.diagram(file='output/brandao_f3_pfd_full', format='png', auxiliaries=True, number=True)
f3_sys.save_report('output/brandao_f3_report.xlsx')