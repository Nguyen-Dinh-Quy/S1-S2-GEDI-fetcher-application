""" Module for pushing to Hugging Face. """
import glob
from .naming import repo_dir, s1s2_name, shot_dir, shot_name, s1s2_folder, s1s2_dir
from huggingface_hub import HfApi
from .config import Config
from .regions import Site
from pathlib import Path

def push_to_hf(site: Site, api: HfApi, years: list | None = Config.get_years()) -> None:

    HF_REPO_ID = Config.get_hf_repo_id()
    is_owner = api.whoami()['name'] == HF_REPO_ID.split('/')[0]
    in_repo = set(api.list_repo_files(HF_REPO_ID, repo_type='dataset'))
    to_upload = []

    for y in years:
        dest = f'{repo_dir(site)}/S1_S2_GEDI/{s1s2_name(site, y)}.tif'
        if dest in in_repo:
            continue
        if (any(s1s2_dir(site).glob(f'{s1s2_name(site, y)}*.tif'))
              and (shot_dir(site) / f'{shot_name(site, y)}.tif').exists()):  # exported AND passed step B
            to_upload.append(y)
    if to_upload:
        api.upload_folder(folder_path=s1s2_dir(site), path_in_repo=f'{repo_dir(site)}/S1_S2_GEDI',
                          repo_id=HF_REPO_ID, repo_type='dataset',
                          allow_patterns=[f'{s1s2_name(site, y)}*.tif' for y in to_upload],
                          commit_message=f'{site.name}: S1-S2-GEDI files', create_pr = (not is_owner))
        print(f'{site.name}: uploaded S1-S2-GEDI for {to_upload}')
    # shot_number files, CSVs and the check report (small)
    if shot_dir(site).exists():
        api.upload_folder(folder_path=shot_dir(site), path_in_repo=f'{repo_dir(site)}/shot_number', repo_id=HF_REPO_ID,
                        repo_type='dataset', allow_patterns=[f'{shot_name(site, y)}*' for y in Config.get_years()] + ['shot_number_check_report.csv'],
                        commit_message=f'{site.name}: GEDI shot_number (int64)', create_pr = (not is_owner))
        print(f'{site.name}: shot_number uploaded')
