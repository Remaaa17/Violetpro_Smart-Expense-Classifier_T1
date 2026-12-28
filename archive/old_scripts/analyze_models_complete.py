"""
Complete Models Directory Analysis
Analyzes every file and folder in models/ directory
"""

import os
import json
from pathlib import Path
from datetime import datetime

def get_folder_size(folder):
    """Calculate total size of all files in folder"""
    total = 0
    try:
        for entry in os.scandir(folder):
            if entry.is_file():
                total += entry.stat().st_size
            elif entry.is_dir():
                total += get_folder_size(entry.path)
    except:
        pass
    return total

def analyze_directory(base_path):
    """Analyze complete models directory structure"""
    
    base_path = Path(base_path)
    
    print("="*80)
    print("COMPLETE MODELS DIRECTORY ANALYSIS")
    print("="*80)
    print(f"Base Path: {base_path}")
    print(f"Analysis Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80)
    
    # Get all subdirectories
    subdirs = [d for d in base_path.iterdir() if d.is_dir()]
    
    # Get root files
    root_files = [f for f in base_path.iterdir() if f.is_file()]
    
    print(f"\n📁 ROOT DIRECTORY: {base_path.name}/")
    print("-"*80)
    
    # Analyze root files
    if root_files:
        print("\nFiles in root:")
        for file in sorted(root_files):
            size_kb = file.stat().st_size / 1024
            modified = datetime.fromtimestamp(file.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
            print(f"  📄 {file.name:40s} {size_kb:>10.2f} KB   {modified}")
    else:
        print("  (No files in root)")
    
    # Analyze each subdirectory
    for subdir in sorted(subdirs):
        print(f"\n\n📁 FOLDER: {subdir.name}/")
        print("-"*80)
        
        # Get folder info
        folder_size = get_folder_size(subdir)
        folder_size_kb = folder_size / 1024
        folder_size_mb = folder_size / (1024 * 1024)
        
        # Count files
        all_files = list(subdir.rglob('*'))
        file_count = sum(1 for f in all_files if f.is_file())
        
        # Get files by type
        pkl_files = list(subdir.glob('*.pkl'))
        joblib_files = list(subdir.glob('*.joblib'))
        json_files = list(subdir.glob('*.json'))
        md_files = list(subdir.glob('*.md'))
        txt_files = list(subdir.glob('*.txt'))
        other_files = [f for f in subdir.iterdir() if f.is_file() and 
                      f.suffix not in ['.pkl', '.joblib', '.json', '.md', '.txt']]
        
        print(f"Total Files: {file_count}")
        print(f"Total Size: {folder_size_mb:.2f} MB ({folder_size_kb:.2f} KB)")
        
        # List files by type
        if pkl_files:
            print(f"\n  🔸 PKL Files ({len(pkl_files)}):")
            for f in sorted(pkl_files):
                size_kb = f.stat().st_size / 1024
                modified = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                print(f"     • {f.name:40s} {size_kb:>10.2f} KB   {modified}")
        
        if joblib_files:
            print(f"\n  🔸 JOBLIB Files ({len(joblib_files)}):")
            for f in sorted(joblib_files):
                size_kb = f.stat().st_size / 1024
                modified = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                print(f"     • {f.name:40s} {size_kb:>10.2f} KB   {modified}")
        
        if json_files:
            print(f"\n  🔸 JSON Files ({len(json_files)}):")
            for f in sorted(json_files):
                size_kb = f.stat().st_size / 1024
                modified = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                print(f"     • {f.name:40s} {size_kb:>10.2f} KB   {modified}")
                
                # Read JSON content
                try:
                    with open(f, 'r', encoding='utf-8') as file:
                        data = json.load(file)
                        print(f"        Content: {list(data.keys())}")
                except:
                    pass
        
        if md_files:
            print(f"\n  🔸 Markdown Files ({len(md_files)}):")
            for f in sorted(md_files):
                size_kb = f.stat().st_size / 1024
                modified = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                print(f"     • {f.name:40s} {size_kb:>10.2f} KB   {modified}")
        
        if txt_files:
            print(f"\n  🔸 TXT Files ({len(txt_files)}):")
            for f in sorted(txt_files):
                size_kb = f.stat().st_size / 1024
                modified = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                print(f"     • {f.name:40s} {size_kb:>10.2f} KB   {modified}")
        
        if other_files:
            print(f"\n  🔸 Other Files ({len(other_files)}):")
            for f in sorted(other_files):
                size_kb = f.stat().st_size / 1024
                modified = datetime.fromtimestamp(f.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
                print(f"     • {f.name:40s} {size_kb:>10.2f} KB   {modified}")
        
        # Check for subdirectories
        subdirs_in_folder = [d for d in subdir.iterdir() if d.is_dir()]
        if subdirs_in_folder:
            print(f"\n  📁 Subdirectories ({len(subdirs_in_folder)}):")
            for sub in sorted(subdirs_in_folder):
                sub_size = get_folder_size(sub)
                sub_size_kb = sub_size / 1024
                sub_file_count = sum(1 for _ in sub.rglob('*') if _.is_file())
                print(f"     • {sub.name}/ ({sub_file_count} files, {sub_size_kb:.2f} KB)")
                
                # List files in subdirectory
                for f in sorted(sub.iterdir()):
                    if f.is_file():
                        size_kb = f.stat().st_size / 1024
                        print(f"        - {f.name:40s} {size_kb:>10.2f} KB")
        
        if file_count == 0:
            print("  ⚠️  EMPTY FOLDER")
    
    # Summary
    print("\n\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    total_subdirs = len(subdirs)
    empty_subdirs = sum(1 for d in subdirs if not any(d.iterdir()))
    non_empty_subdirs = total_subdirs - empty_subdirs
    
    print(f"\nTotal Subdirectories: {total_subdirs}")
    print(f"  • Non-Empty: {non_empty_subdirs}")
    print(f"  • Empty: {empty_subdirs}")
    
    # Count file types
    all_files_in_models = list(base_path.rglob('*'))
    total_files = sum(1 for f in all_files_in_models if f.is_file())
    pkl_count = sum(1 for f in all_files_in_models if f.is_file() and f.suffix == '.pkl')
    joblib_count = sum(1 for f in all_files_in_models if f.is_file() and f.suffix == '.joblib')
    json_count = sum(1 for f in all_files_in_models if f.is_file() and f.suffix == '.json')
    md_count = sum(1 for f in all_files_in_models if f.is_file() and f.suffix == '.md')
    
    total_size = get_folder_size(base_path)
    total_size_mb = total_size / (1024 * 1024)
    
    print(f"\nTotal Files: {total_files}")
    print(f"  • .pkl files: {pkl_count}")
    print(f"  • .joblib files: {joblib_count}")
    print(f"  • .json files: {json_count}")
    print(f"  • .md files: {md_count}")
    print(f"  • Other: {total_files - pkl_count - joblib_count - json_count - md_count}")
    
    print(f"\nTotal Size: {total_size_mb:.2f} MB")
    
    # Identify model sets
    print("\n\nMODEL SETS IDENTIFIED:")
    print("-"*80)
    
    model_sets = {}
    for subdir in subdirs:
        pkl_files = list(subdir.glob('*.pkl'))
        joblib_files = list(subdir.glob('*.joblib'))
        
        if pkl_files or joblib_files:
            # Look for classifier files
            classifiers = [f for f in pkl_files + joblib_files 
                          if 'bayes' in f.name.lower() or 
                             'logistic' in f.name.lower() or 
                             'svm' in f.name.lower() or
                             'lightgbm' in f.name.lower() or
                             'forest' in f.name.lower() or
                             'classifier' in f.name.lower()]
            
            # Look for vectorizer
            vectorizers = [f for f in pkl_files + joblib_files 
                          if 'vectorizer' in f.name.lower() or 'tfidf' in f.name.lower()]
            
            # Look for encoder
            encoders = [f for f in pkl_files + joblib_files 
                       if 'encoder' in f.name.lower() or 'label' in f.name.lower()]
            
            if classifiers:
                model_sets[subdir.name] = {
                    'classifiers': len(classifiers),
                    'vectorizers': len(vectorizers),
                    'encoders': len(encoders),
                    'complete': len(vectorizers) > 0 and len(encoders) > 0
                }
    
    for folder, info in sorted(model_sets.items()):
        status = "✅ COMPLETE" if info['complete'] else "⚠️  INCOMPLETE"
        print(f"\n{folder}/")
        print(f"  Classifiers: {info['classifiers']}")
        print(f"  Vectorizers: {info['vectorizers']}")
        print(f"  Encoders: {info['encoders']}")
        print(f"  Status: {status}")
    
    print("\n" + "="*80)
    print("Analysis Complete!")
    print("="*80)

if __name__ == "__main__":
    analyze_directory("models")
