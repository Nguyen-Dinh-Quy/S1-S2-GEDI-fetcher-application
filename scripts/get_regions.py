"""Download regions from the Hugging Face repo onto the HPC server.

Inside tmux, with a read token set:
    read -s -p "Paste HF token: " HF_TOKEN; echo; export HF_TOKEN
    python3 get_regions.py CaMau CanGio

Files land in OUT/{REGION}/S1_S2_GEDI/ and OUT/{REGION}/shot_number/. Downloaded files are skipped,
so it can be re-run after a dropped connection.
"""
import sys
import time

from huggingface_hub import hf_hub_download, list_repo_files

REPO = 'WindyTheNguyen/camau-s1-s2-gedi'
OUT = '/project/carbon-stock/vietnam_mangrove'

regions = sys.argv[1:]
files = [f for f in list_repo_files(REPO, repo_type='dataset') if f.split('/')[0] in regions]
print(len(files), 'files')
for i, f in enumerate(files, 1):
    for attempt in range(1, 6):
        try:
            print(f'[{i}/{len(files)}] {f}', flush=True)
            hf_hub_download(REPO, f, repo_type='dataset', local_dir=OUT)
            break
        except Exception as e:
            print('  retry in 30 s:', str(e)[:100], flush=True)
            time.sleep(30)
print('All done')
