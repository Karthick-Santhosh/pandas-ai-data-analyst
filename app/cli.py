"""CLI: python -m app.cli data/sales.csv "total revenue by region" """
import sys
from .analyst import load_csv, clean, profile, ask
def main():
    if len(sys.argv)<3: print(__doc__); return
    df=clean(load_csv(sys.argv[1]))
    print(profile(df)); print(ask(df, " ".join(sys.argv[2:])))
if __name__=="__main__": main()
