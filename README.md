# CMB418-meng-research-project

BioSTEAM models for my MEng project: process simulation and LCA of an *Ulva* biorefinery producing a protein-rich feed ingredient.

**Current model:** a preliminary learning model of the fermentation route (F3) from Brandão et al. (2025), on a basis of 100 kg/h. It isn't the final route.

## Files
- `seaweed_chemicals.py`: seaweed components (protein, glucan, xylan, rhamnan, ash and so on)
- `brandao_f3.py`: feed stream and unit operations
- `brandao_f3_system.py`: builds and simulates the system, and saves the PFD and report to `output/`

## Run
```
pip install -r requirements.txt
python brandao_f3_system.py
```
Written in Python 3.12.