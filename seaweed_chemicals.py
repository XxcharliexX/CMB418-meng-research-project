# -*- coding: utf-8 -*-
"""
Created on Wed Nov 25 15:20:56 2026

@author: catha
"""

# %% Defining components of seaweed

# Rhamnan modelled as an anhydro-rhamnose unit (C₆H₁₀O₄), by analogy with 
# BioSTEAM's glucan and xylan; physical properties assumed equal to glucan.

import biosteam as bst

def create_chemicals():
    # Chemicals I define myself (not in the database, or the database gets them wrong)
    Glucan = bst.Chemical('Glucan', search_db=False, formula = 'C6H10O5', phase='s', default=True)
    Rhamnan = bst.Chemical('Rhamnan', search_db=False, formula= 'C6H10O4', phase='s', default=True)
    Unknown = bst.Chemical('Unknown', search_db=False, MW = 1, phase='s', default=True)
    
    # Dissolved salt: lock as liquid, density from BioSTEAM's rho_solute (assumption)
    # Needed for neutralisation step
    Na2SO4 = bst.Chemical('Na2SO4', phase='l', rho=1540, default=True)
    
    # Dissolved salts and nutrients: lock as liquid solutes,
    # Solute density 1,540 kg/m³: default value (rho_solute) in thermosteam vX (BioSTEAM 2.54.0),
    #_biorefinery_chemicals.py, which states it agrees with SuperPro sugarcane models.
    # Available on the BioSTEAM GitHub.
    MgSO4 = bst.Chemical('MgSO4', phase='l', rho=1540, default=True)
    MnSO4 = bst.Chemical('MnSO4', phase='l', rho=1540, default=True)
    DAHC = bst.Chemical('DAHC', search_ID='3012-65-5', phase='l', rho=1540, default=True)  # di-ammonium hydrogen citrate

    Yeast = bst.Chemical('Yeast', search_db=False, formula='CH1.61O0.56',
                         phase='s', rho=1112.6, default=True)
    # Chemicals from the database
    Rhamnose = bst.Chemical('Rhamnose', search_ID='L-Rhamnose', phase='l')
    Glucose = bst.Chemical('Glucose', phase='l')
    Xylose = bst.Chemical('Xylose', phase='l')
    HMF = bst.Chemical('HMF', phase='l')
    LacticAcid = bst.Chemical('LacticAcid', phase='l')

    chemicals = bst.Chemicals([
        'Water', 'H2SO4',
        Glucose, Xylose, Rhamnose,
        Glucan, 'Xylan', Rhamnan,
        'Protein', 'Ash', Unknown, 
        HMF, 'Furfural', 
        "NaOH", "H2SO4", Na2SO4,
        MgSO4, MnSO4, DAHC, LacticAcid,
        'Ethanol', 'CO2', 'O2', 'N2', Yeast
    ])
    return chemicals
    
# %%

