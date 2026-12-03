"""Regenerate a native DIM from an explicit pickle source (no old-native reader)."""
import argparse
import os
import shutil
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine import core, serialization, native_serialization

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('destination',type=Path)
    args=p.parse_args()
    if args.source.resolve()==args.destination.resolve():raise ValueError('Source and destination must differ')
    model=core.Model()
    serialization.load_sketchup_model(model,str(args.source))
    temp=args.destination.with_suffix('.regenerate.tmp.dim')
    if temp.exists():raise ValueError('Temporary file already exists')
    try:
        native_serialization.save_sketchup_model(model,str(temp))
        restored=core.Model()
        native_serialization.load_sketchup_model(restored,str(temp))
        expected=(model.GetNumDefinition(),model.GetNumMaterials(),model.GetTopComponent().GetNumEntities())
        actual=(restored.GetNumDefinition(),restored.GetNumMaterials(),restored.GetTopComponent().GetNumEntities())
        if actual!=expected:raise ValueError(f'Roundtrip mismatch: {expected} != {actual}')
        backup=args.destination.with_suffix('.dim.pre-native-v3.bak')
        if backup.exists():raise ValueError('Backup already exists')
        shutil.copy2(args.destination,backup)
        os.replace(temp,args.destination)
        print('Regenerated',args.destination,flush=True)
    finally:
        if temp.exists():temp.unlink()
if __name__=='__main__':main()
