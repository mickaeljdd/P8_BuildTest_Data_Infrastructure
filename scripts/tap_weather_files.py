"""Tap Singer minimal pour Meltano : délègue l'ingestion locale au script run_elt.py.
Pour un projet industriel, cette enveloppe serait remplacée par un vrai tap Singer SDK.
"""
from run_elt import main

if __name__ == "__main__":
    main()
