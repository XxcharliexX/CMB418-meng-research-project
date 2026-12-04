# -*- coding: utf-8 -*-
"""
Created on Wed Nov 25 15:00:55 2026

@author: cathalo
"""

# %% 1. Chemicals
import biosteam as bst

from seaweed_chemicals import create_chemicals
chemicals = create_chemicals()
bst.settings.set_thermo(chemicals)
chemicals.show()

# %% Define the steam with basis and weight fractions for dynamic programming

F1 = bst.Stream('F1', Water=0.207, Ash=0.167, Glucan=0.2115, Xylan = 0.0651,
                Rhamnan = 0.0801, Protein = 0.043, Unknown = 0.2263,
                units='kg/hr')

# scale the whole stream to 100 kg/hr
F1.F_mass = 100    


# %% 2. Streams, assuming 100kg/hr of seaweed basis 

F2 = bst.Stream('F2', H2SO4 = 0.3 * F1.F_mass, units='kg/hr')
F3 = bst.Stream('F3', Water= 10 * F1.F_mass, units='kg/hr')


# %% 3. A unit
M1 = bst.Mixer('M1', ins=(F1,F2, F3), outs='F4')
M1.simulate()
M1.outs[0].show(flow='kg/hr', composition=True)

# %% Get numbers out of a stream
F4 = M1.outs[0]
print(F4.F_mass)              # total mass flow, kg/hr  (your F4)
print(F4.imass['Water'])      # water in F4, kg/hr      (your W_F4)

# %% Hydrolysis reaction defintion

hydrolysis = bst.ParallelReaction([
# Main hydrolysis: Brandão 2025, Table 4 (3% H2SO4, 42% TRS yield)
    bst.Reaction('Glucan + H2O -> Glucose',   reactant='Glucan',  X=0.42),
    bst.Reaction('Xylan + H2O -> Xylose',     reactant='Xylan',   X=0.42),
    bst.Reaction('Rhamnan + H2O -> Rhamnose', reactant='Rhamnan', X=0.42),
    # Side reactions: Humbird et al. 2011, Table 6 (corn stover, placeholder)
    bst.Reaction('Glucan -> HMF + 2 H2O',     reactant='Glucan',  X=0.003),
    bst.Reaction('Xylan -> Furfural + 2 H2O', reactant='Xylan',   X=0.05),
])

# %% Reactor unit
R1 = bst.SinglePhaseReactor(
    'R1', ins=F4, outs='F5',
    reactions=hydrolysis,
    T=121 + 273.15,   # operating temperature, K
    P=2e5,            # operating pressure, Pa (about 2 bar, like an autoclave)
    tau=0.5,          # residence time, hr (30 min)
)
R1.simulate()
R1.show(flow='kg/hr')
F5 = R1.outs[0]

# %% Neutralisation 

neutralisation = bst.Reaction(
    'H2SO4 + 2 NaOH -> Na2SO4 + 2 H2O', reactant='H2SO4', X=1
    )

# %% Neutralisation streams and reactor unit

# F6 is NaOH slurry being addded, calculated from stochimetry
F6 = bst.Stream('F6',units='kg/hr')
F6.imol['NaOH'] = 2 * F5.imol['H2SO4']

# Water that comes with 8 M NaOH (assumption: 8 M = 320 g NaOH/L, density ~1.27 kg/L,
# Assummption based on Sodium Hydroxide Density-Concentration Table Calculator: 
# https://www.handymath.com/cgi-bin/naohtble3.cgi?submit=Entry
# Found to be between 1.2629-1.3064 
# so ~950 g water per L of solution)
F6.imass['Water'] = F6.imass['NaOH'] * (950 / 320)

T1 = bst.SinglePhaseReactor(
    'T1', ins=(F5, F6), outs='F7',
    reactions=neutralisation,
    T=25 + 273.15,    # assumption: slurry cooled to room temperature before pH adjustment
    tau=0.25,         # assumption: 15 min, only affects vessel sizing
)
T1.simulate()
F7 = T1.outs[0]
F7.show(flow='kg/hr', N=20)

# %% Medium make-up (Brandão 2025, Table 2 caption: recipe per litre of medium)
V_F7 = F7.F_vol * 1000          # L/hr (F_vol is in m3/hr)
V_medium = V_F7 / 0.813         # L/hr of final medium (slurry is 813 mL per L)

# CSL: 40 mL per L medium
# Assumptions: density ~1.2 kg/L; 50% water, 25% protein, 25% lactic acid (Humbird 2011)
# Density is NOT in Humbird it needs its own source
CSL_mass = 0.040 * V_medium * 1.2     # kg/hr
F8 = bst.Stream('F8', Water=0.50*CSL_mass, Protein=0.25*CSL_mass,
                LacticAcid=0.25*CSL_mass, units='kg/hr')

# Salts: g per L medium -> kg/hr (divide by 1000)
F9 = bst.Stream('F9',
                DAHC=2.0 * V_medium / 1000,
                MgSO4=0.2 * V_medium / 1000,
                MnSO4=0.05 * V_medium / 1000,
                units='kg/hr')

# CHECK: per litre of medium, slurry (813 mL) + CSL (40 mL) = 853 mL; salts add ~no volume.
# ~147 mL/L of medium isn't added by any stream: fNot stated in Brandao could just be water
# (Table 2 caption / methods), e.g. water or inoculum. Until then, F10 is ~15% smaller than
# V_medium, so CSL and salts are more concentrated than the recipe. Mass balance still closes.

M2 = bst.Mixer('M2', ins=(F7, F8, F9), outs='F10')
M2.simulate()
F10 = M2.outs[0]
F10.show(flow='kg/hr', N=25)
print(V_F7, V_medium, F10.F_mass)

# %% Bioreactor (Brandão 2025, Section 4.7.3: S. cerevisiae, 30 °C, 141 h, aerated)
fermentation = bst.ParallelReaction([
    # Ethanol: X = 0.25 g/g (Brandão Table 5) ÷ 0.511 g/g (theoretical maximum) = 0.49. 
    # Simplification: assumes the yield applies to all the glucose fed, not just
    # the glucose consumed.
    bst.Reaction('Glucose -> 2 Ethanol + 2 CO2', reactant='Glucose', X=0.49),
    # Growth stoichiometry of the standard form (Doran's Bioprocess engineering prinpiplces pg116),
    # simplified by omitting the nitrogen source, as BioSTEAM's yeast formula (CH₁.₆₁O₀.₅₆) contains no N. 
    
    # X = 0.27: fraction of glucose going to yeast growth. ASSUMPTION, chosen to give ~0.1 g yeast/g glucose:
    # at full conversion this equation makes 3 x 22.6 = ~68 g yeast per 180 g glucose (0.38 g/g),
    # and 0.1 / 0.38 = ~0.27. Literature for S. cerevisiae making ethanol under aeration is ~0.16 g/g
    # (Postma et al.), so this is a lower placeholder in the same range.
    bst.Reaction('Glucose + 2.6325 O2 -> 3 Yeast + 3 CO2 + 3.585 H2O', reactant='Glucose', X=0.27),
])

# Glucose feed: 500 g/L solution (Brandão Sec. 4.7). Amount PLACEHOLDER (20 kg/hr, arbitrary):
# Brandão doesn't report how much glucose was fed, and it can't be read reliably from Fig. 9.
# density of 500 g/L glucose solution assumed ≈ 1.18 kg/L
F11 = bst.Stream('F11', Glucose=20, Water=20 * 1.36, units='kg/hr')
F12 = bst.Stream('F12', phase='g')     # air: left empty, the bioreactor sizes it to meet O2 demand

R2 = bst.AeratedBioreactor(
    'R2', ins=(F10, F12, F11), outs=('F13', 'F14'),   # F13 vent gas, F14 broth
    reactions=fermentation,
    T=30 + 273.15,
    tau=141,
)

# %% Freeze dryer: modelled as a splitter (fraction of each component to the first outlet, the vapour)
D1 = bst.Splitter(
    'D1', ins=R2.outs[1], outs=('F15', 'F16'),        # F15 removed vapour, F16 dried product
    split={'Water': 0.99, 'Ethanol': 1, 'Furfural': 1},   # PLACEHOLDER: tune water to give 16% moisture (Table 2)
)

